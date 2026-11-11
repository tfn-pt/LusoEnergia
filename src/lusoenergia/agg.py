"""Agregações de energia e cobertura temporal."""
import pandas as pd


def energia(df: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Agrega kWh e cobertura por frequência a partir da potência em kW."""
    consumida = df["Global_active_power"].div(60).resample(freq).sum(min_count=1)
    inicio = df.index.min().normalize()
    fim = df.index.max().normalize() + pd.Timedelta(days=1) - pd.Timedelta(minutes=1)
    indice = pd.date_range(inicio, fim, freq="min")
    presente = df["Global_active_power"].reindex(indice).notna().astype(int)
    observadas = presente.resample(freq).sum().reindex(consumida.index, fill_value=0)
    esperadas = pd.Series(1, index=indice).resample(freq).sum().reindex(consumida.index)
    return pd.DataFrame({"kwh": consumida, "cobertura": observadas.div(esperadas)})
