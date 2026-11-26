"""Sinais de mudança e alarmes ADWIN para séries temporais."""
import numpy as np
import pandas as pd
from river import drift
from lusoenergia.ausencias import wilson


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
    if n % len(fatores):
        raise ValueError("n tem de ser divisível pelo número de fatores.")
    multiplicadores = np.repeat(np.asarray(fatores, dtype=float), n // len(fatores))
    multiplicadores = rng.permutation(multiplicadores)
    alterada = serie.copy()
    valores = alterada.loc[datas].to_numpy(dtype=float) * multiplicadores
    alterada.loc[datas] = valores
    registo = pd.DataFrame({"data": datas, "fator": multiplicadores,
                            "real": serie.loc[datas].to_numpy(), "anomalia": valores})
    return alterada, registo


def recall_por_fator(alarmes: pd.DatetimeIndex, injecoes: pd.DataFrame) -> list[dict]:
    """Resume recall por fator, considerando deteção até um dia da injeção."""
    linhas = []
    for fator, grupo in injecoes.groupby("fator", sort=True):
        detetadas = grupo["data"].map(
            lambda data: (alarmes - pd.Timestamp(data)).to_series().abs().le(
                pd.Timedelta(days=1)).any())
        k, n = int(detetadas.sum()), len(grupo)
        inferior, superior = wilson(k, n)
        linhas.append({"fator": float(fator), "k": k, "n": n,
                       "recall": k / n, "ic95_inferior": inferior,
                       "ic95_superior": superior})
    return linhas


def grelha_zscore(serie: pd.Series, injecoes: pd.DataFrame, janelas: list[int],
                  limiares: list[float], alphas: list[float]) -> pd.DataFrame:
    """Mede falsos alarmes mensais e recall ao variar janela, limiar e alpha."""
    linhas = []
    meses = serie.index.to_period("M").nunique()
    for alpha in alphas:
        filtrada = serie.ewm(alpha=alpha, adjust=False).mean()
        for janela in janelas:
            z = zscore_janela(filtrada, janela).abs()
            for limiar in limiares:
                alarmes = pd.DatetimeIndex(z.index[z.ge(limiar)])
                por_fator = recall_por_fator(alarmes, injecoes)
                deteccoes = sum(item["k"] for item in por_fator)
                total = sum(item["n"] for item in por_fator)
                falsos = _alarmes_falsos(alarmes, injecoes["data"])
                linhas.append({"janela": janela, "limiar": limiar,
                               "ewma_alpha": alpha, "fa": len(falsos) / meses,
                               "recall": deteccoes / total, "n_alarmes": len(alarmes),
                               "recall_por_fator": por_fator})
    return pd.DataFrame(linhas)


def _alarmes_falsos(alarmes: pd.DatetimeIndex, datas_injecao: pd.Series) -> pd.DatetimeIndex:
    """Filtra alarmes a mais de um dia de qualquer injeção conhecida."""
    injetadas = pd.DatetimeIndex(datas_injecao)
    return pd.DatetimeIndex([alarme for alarme in alarmes
        if (injetadas - alarme).to_series().abs().gt(pd.Timedelta(days=1)).all()])


def classificar_alarmes_zscore(diario: pd.DataFrame, cfg: dict, feriados: set,
                               ferias: pd.DataFrame, limiar: float,
                               n: int = 5) -> pd.DataFrame:
    """Classifica os maiores alarmes por evidência temporal, sem atribuir causa."""
    from lusoenergia.ausencias import detetar_episodios
    alpha, janela = cfg["stream"]["ewma_alpha"], cfg["stream"]["janela_dias"]
    suavizada = diario.kwh.ewm(alpha=alpha, adjust=False).mean()
    z = zscore_janela(suavizada, janela)
    candidatos = z[z.abs().ge(limiar)].abs().nlargest(n).index
    falhas = diario.index[diario.cobertura.lt(cfg["qualidade"]["cobertura_diaria_min"])]
    episodios = detetar_episodios(diario, cfg)
    dias_ausencia = pd.DatetimeIndex([d for ep in episodios.itertuples(index=False)
                                     for d in pd.date_range(ep.inicio, ep.fim, freq="D")])
    dias_ferias = _expandir_ferias(ferias)
    return _rotular_alarmes(candidatos, z, diario, feriados, falhas,
                            dias_ausencia, dias_ferias, cfg)


def _expandir_ferias(ferias: pd.DataFrame) -> pd.DatetimeIndex:
    """Expande férias verificadas para dias, respeitando fim exclusivo."""
    if ferias.empty:
        return pd.DatetimeIndex([])
    datas = [pd.date_range(r.inicio, pd.Timestamp(r.fim) - pd.Timedelta(days=1), freq="D")
             for r in ferias.itertuples(index=False)]
    return pd.DatetimeIndex(np.concatenate(datas))


def _rotular_alarmes(datas, z, diario, feriados, falhas, ausencias, ferias, cfg):
    """Aplica precedência de contexto para rótulos exploratórios real/falso."""
    linhas = []
    for data in datas:
        vizinhos = pd.date_range(data - pd.Timedelta(days=1), periods=3, freq="D")
        dia = pd.Timestamp(data)
        contexto = "falha" if dia in falhas or vizinhos.isin(falhas).any() else None
        if contexto is None and dia in ausencias:
            contexto = "ausência"
        if contexto is None and (dia.date() in feriados or dia in ferias):
            contexto = "feriado"
        if contexto:
            classe = "falso"
        elif z.loc[dia] > 0 and pd.notna(diario.loc[dia, "kwh"]):
            classe, contexto = "real", "pico real"
        else:
            classe, contexto = "não identificável", "não identificável"
        linhas.append({"data": dia, "z": float(z.loc[dia]),
                       "valor": diario.loc[dia, "kwh"],
                       "classificacao": classe, "explicacao": contexto})
    return pd.DataFrame(linhas)
