"""Sinais de mudança e alarmes ADWIN para séries temporais."""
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


def correr_adwin(serie: pd.Series, sinal: str) -> pd.DataFrame:
    """Devolve instantes ADWIN para uma série diária ou subdiária."""
    detetor = drift.ADWIN()
    alarmes = []
    for instante, valor in serie.dropna().items():
        detetor.update(float(valor))
        if detetor.drift_detected:
            alarmes.append({"sinal": sinal, "t": instante})
    return pd.DataFrame(alarmes, columns=["sinal", "t"])
