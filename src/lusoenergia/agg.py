"""Agregações de energia e cobertura temporal."""
import pandas as pd
from lusoenergia.quality import gap_runs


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


def diario(df: pd.DataFrame, min_cobertura: float = 0.8,
           falha_medicao_min: int | None = None) -> pd.DataFrame:
    """Agrega kWh, submedidas, noite e tensão, mascarando dias inválidos."""
    if falha_medicao_min is None:
        from lusoenergia.config import carregar_config
        falha_medicao_min = carregar_config()["qualidade"]["falha_medicao_min"]
    resultado = energia(df, "D")
    extras = {
        "cozinha_kwh": ("Sub_metering_1", 1000),
        "lavandaria_kwh": ("Sub_metering_2", 1000),
        "aquecimento_kwh": ("Sub_metering_3", 1000),
        "tensao_media": ("Voltage", 1),
    }
    for destino, (origem, divisor) in extras.items():
        if origem in df:
            medida = df[origem].div(divisor)
            resultado[destino] = medida.resample("D").sum(min_count=1) if divisor == 1000 else medida.resample("D").mean()
    if "Global_active_power" in df:
        noite = df.loc[df.index.hour < 6, "Global_active_power"].div(60)
        resultado["noite_kwh"] = noite.resample("D").sum(min_count=1)
    invalidos = resultado["cobertura"] < min_cobertura
    lacunas = gap_runs(df["Global_active_power"])
    for linha in lacunas.itertuples(index=False):
        if linha.duracao_min > falha_medicao_min:
            dias = pd.date_range(pd.Timestamp(linha.inicio).normalize(),
                                 pd.Timestamp(linha.fim).normalize(), freq="D")
            invalidos |= resultado.index.isin(dias)
    resultado.loc[invalidos, resultado.columns != "cobertura"] = float("nan")
    return resultado


def perfil_diario(df: pd.DataFrame, min_cobertura: float = 0.8,
                  falha_medicao_min: int | None = None) -> pd.DataFrame:
    """Calcula consumo horário médio ao longo dos dias observados."""
    horario = energia(df, "h")
    dias_validos = diario(df, min_cobertura, falha_medicao_min).dropna(subset=["kwh"]).index
    horario = horario.loc[horario.index.normalize().isin(dias_validos)]
    return horario.assign(hora=horario.index.hour).groupby("hora").mean()


def perfil_semanal(df: pd.DataFrame, min_cobertura: float = 0.8,
                   falha_medicao_min: int | None = None) -> pd.DataFrame:
    """Calcula energia diária média por dia da semana, sem dias incompletos."""
    dias = diario(df, min_cobertura, falha_medicao_min)
    perfil = dias.assign(dia_semana=dias.index.dayofweek).groupby("dia_semana").mean()
    return perfil.rename_axis("dia_semana")


def sumario_hora_dia_semana(df: pd.DataFrame) -> pd.DataFrame:
    """Resume kWh médio e número de horas por hora e dia da semana."""
    horas = energia(df, "h")["kwh"].rename("kwh").to_frame()
    horas["dia_semana"] = horas.index.dayofweek
    horas["hora"] = horas.index.hour
    return horas.groupby(["hora", "dia_semana"])["kwh"].agg(
        kwh="mean", n="count").reset_index()
