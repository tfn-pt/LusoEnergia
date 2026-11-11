"""Representações não supervisionadas dos perfis horários diários."""
import pandas as pd


def matriz_perfis(df: pd.DataFrame, min_cobertura: float) -> pd.DataFrame:
    """Constrói perfis dia × 24 horas normalizados por consumo diário."""
    hora = df["Global_active_power"].resample("h").mean()
    cobertura_hora = df["Global_active_power"].resample("h").count().div(60)
    matriz = hora.to_frame("valor").assign(data=lambda x: x.index.normalize(),
                                           hora=lambda x: x.index.hour)
    matriz = matriz.pivot(index="data", columns="hora", values="valor")
    cobertura_dia = cobertura_hora.resample("D").mean()
    matriz = matriz.reindex(columns=range(24)).dropna()
    matriz = matriz.loc[cobertura_dia.reindex(matriz.index).ge(min_cobertura)]
    matriz = matriz.loc[matriz.sum(axis=1) > 0]
    return matriz.div(matriz.sum(axis=1), axis=0).dropna()
