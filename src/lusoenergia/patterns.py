"""Diagnósticos exploratórios com drill-down de padrões medidos."""
import pandas as pd
from lusoenergia.agg import diario, energia


def diagnosticar_pico_diario(df: pd.DataFrame, cfg: dict) -> dict:
    """Resume o dia válido de maior consumo e o seu perfil horário."""
    dias = diario(df, cfg["qualidade"]["cobertura_diaria_min"],
                  cfg["qualidade"]["falha_medicao_min"])
    dias_validos = dias.dropna(subset=["kwh"])
    data = dias_validos["kwh"].idxmax()
    semana = dias_validos.loc[dias_validos.index.dayofweek == data.dayofweek, "kwh"]
    inicio = data
    fim = inicio + pd.Timedelta(days=1) - pd.Timedelta(minutes=1)
    minuto = df.loc[inicio:fim]
    horas = energia(minuto, "h")["kwh"]
    sub = {f"sub_metering_{i}_kwh": float(minuto[f"Sub_metering_{i}"].sum() / 1000)
           for i in (1, 2, 3)}
    resumo = {"data": data, "kwh": float(dias_validos.loc[data, "kwh"]),
              "cobertura": float(dias.loc[data, "cobertura"]),
              "mediana_mesmo_dia_semana": float(semana.median()),
              "n_mesmo_dia_semana": int(semana.count())}
    return {"resumo": resumo, "horas": horas, "submedidas": sub}
