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


def diario(df: pd.DataFrame, min_cobertura: float = 0.8) -> pd.DataFrame:
    """Calcula energia diária e mascara dias abaixo da cobertura mínima."""
    resultado = energia(df, "D")
    resultado.loc[resultado["cobertura"] < min_cobertura, "kwh"] = float("nan")
    return resultado


def perfil_diario(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula consumo horário médio ao longo dos dias observados."""
    horario = energia(df, "h")
    return horario.assign(hora=horario.index.hour).groupby("hora").mean()


def perfil_semanal(df: pd.DataFrame, min_cobertura: float = 0.8) -> pd.DataFrame:
    """Calcula energia diária média por dia da semana, sem dias incompletos."""
    dias = diario(df, min_cobertura)
    perfil = dias.assign(dia_semana=dias.index.dayofweek).groupby("dia_semana").mean()
    return perfil.rename_axis("dia_semana")
