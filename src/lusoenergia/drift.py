"""Sinais de mudança e alarmes ADWIN para séries temporais."""
import numpy as np
import pandas as pd
from river import drift


def sinais_abc(serie: pd.Series) -> pd.DataFrame:
    """Calcula série bruta, resíduo semanal e resíduo ao lag de sete dias."""
    if not isinstance(serie.index, pd.DatetimeIndex):
        raise TypeError("A série tem de usar DatetimeIndex.")
    idx = serie.index
    grupos = [idx.dayofweek, idx.time]
    perfil = serie.groupby(grupos).transform("median")
    indice_lag = idx - pd.Timedelta(days=7)
    lag = serie.reindex(indice_lag)
    lag.index = idx
    return pd.DataFrame({"A": serie, "B": serie - perfil, "C": serie - lag}, index=idx)


def zscore_janela(serie: pd.Series, janela: int) -> pd.Series:
    """Calcula z-score contra a janela histórica anterior, sem fuga temporal."""
    if janela < 1:
        raise ValueError("A janela tem de ser positiva.")
    anterior = serie.shift(1).rolling(janela, min_periods=janela)
    media, desvio = anterior.mean(), anterior.std(ddof=0)
    delta = serie - media
    z = delta.div(desvio.replace(0, float("nan")))
    z.loc[desvio.eq(0) & delta.eq(0)] = 0.0
    z.loc[desvio.eq(0) & delta.gt(0)] = float("inf")
    z.loc[desvio.eq(0) & delta.lt(0)] = float("-inf")
    return z.rename("z")


def correr_adwin(serie: pd.Series, sinal: str) -> pd.DataFrame:
    """Devolve instantes ADWIN para uma série diária ou subdiária."""
    detetor = drift.ADWIN()
    alarmes = []
    for instante, valor in serie.dropna().items():
        detetor.update(float(valor))
        if detetor.drift_detected:
            alarmes.append({"sinal": sinal, "t": instante})
    return pd.DataFrame(alarmes, columns=["sinal", "t"])


def injetar_anomalias(serie: pd.Series, n: int = 100, *, rng,
                      fatores: list[float] | None = None) -> tuple[pd.Series, pd.DataFrame]:
    """Multiplica dias observados por fatores, com injeções ≥7 dias separadas."""
    if not isinstance(serie.index, pd.DatetimeIndex):
        raise TypeError("A série tem de usar DatetimeIndex diário.")
    if fatores is None:
        from lusoenergia.config import carregar_config
        fatores = carregar_config()["drift"]["fatores"]
    ordem_fases = rng.permutation(7)
    candidatos = []
    for fase in ordem_fases:
        fase_datas = serie.index[int(fase)::7]
        validas = fase_datas[serie.reindex(fase_datas).notna()]
        if len(validas) > len(candidatos):
            candidatos = validas.tolist()
    if len(candidatos) < n:
        raise ValueError(f"Há {len(candidatos)} dias separados por sete dias; são pedidos {n}.")
    datas = pd.DatetimeIndex(rng.choice(candidatos, size=n, replace=False)).sort_values()
    multiplicadores = np.resize(np.asarray(fatores, dtype=float), n)
    multiplicadores = rng.permutation(multiplicadores)
    alterada = serie.copy()
    valores = alterada.loc[datas].to_numpy(dtype=float) * multiplicadores
    alterada.loc[datas] = valores
    registo = pd.DataFrame({"data": datas, "fator": multiplicadores,
                            "real": serie.loc[datas].to_numpy(), "anomalia": valores})
    return alterada, registo
