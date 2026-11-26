"""Sinalização robusta de valores extremos, sem eliminar observações."""
import pandas as pd


def iqr_flags(serie: pd.Series, k: float = 1.5) -> pd.Series:
    """Marca observações fora de 1,5 IQR para investigação, sem as remover."""
    q1, q3 = serie.quantile([0.25, 0.75])
    amplitude = q3 - q1
    return ((serie < q1 - k * amplitude) | (serie > q3 + k * amplitude)).fillna(False)


def z_robusto(serie: pd.Series) -> pd.Series:
    """Calcula z-score robusto por mediana e MAD, sem alterar a série."""
    mediana = serie.median()
    mad = (serie - mediana).abs().median()
    if pd.isna(mad):
        return pd.Series(float("nan"), index=serie.index, name=serie.name)
    if mad == 0:
        delta = serie - mediana
        return delta.map(lambda x: 0.0 if x == 0 else float("inf") * (1 if x > 0 else -1))
    return 0.6745 * (serie - mediana) / mad


def pivot_dia_hora(df: pd.DataFrame, coluna: str = "Global_active_power") -> pd.DataFrame:
    """Constrói uma matriz dia × hora para investigar observações extremas."""
    dias = df.index.normalize()
    horas = df.index.hour
    return df[coluna].groupby([dias, horas]).mean().unstack()


def tabela_outliers(serie: pd.Series) -> pd.DataFrame:
    """Lista valores extremos e uma hipótese de investigação, sem os remover."""
    flags = iqr_flags(serie) | z_robusto(serie).abs().gt(3.5)
    tabela = serie.loc[flags].rename("valor").to_frame()
    tabela["hipotese"] = "extremo estatístico; investigar contexto, não eliminar"
    return tabela.reset_index(names="data")


def resumo_descritivo(serie: pd.Series) -> pd.Series:
    """Calcula estatísticas descritivas de uma série sem alterar os dados."""
    return serie.describe(percentiles=[0.25, 0.5, 0.75, 0.95])


def diagnosticar_outliers(diario_df: pd.DataFrame, feriados: set,
                          ferias: pd.DataFrame) -> pd.DataFrame:
    """Sinaliza dias extremos com hipóteses contextuais, sem nunca os eliminar."""
    from lusoenergia.patterns import NOMES_DIAS, _expandir_ferias_set
    validos = diario_df.dropna(subset=["kwh"])
    base = tabela_outliers(validos["kwh"])
    if base.empty:
        return base.assign(dia_semana="", noite_kwh=float("nan"), aquecimento_kwh=float("nan"))
    mediana_noite = float(validos["noite_kwh"].median()) if "noite_kwh" in validos else 0.0
    dias_ferias = _expandir_ferias_set(ferias)
    linhas = []
    for linha in base.itertuples(index=False):
        data = pd.Timestamp(linha.data)
        reg = validos.loc[data]
        noite = float(reg["noite_kwh"]) if "noite_kwh" in reg else float("nan")
        aquec = float(reg["aquecimento_kwh"]) if "aquecimento_kwh" in reg else float("nan")
        linhas.append({
            "data": data, "valor": float(linha.valor),
            "dia_semana": NOMES_DIAS[data.dayofweek],
            "noite_kwh": noite, "aquecimento_kwh": aquec,
            "hipotese": _hipotese_outlier(data, reg, mediana_noite, feriados, dias_ferias),
        })
    return pd.DataFrame(linhas).sort_values("valor", ascending=False).reset_index(drop=True)


def _hipotese_outlier(data: pd.Timestamp, reg: pd.Series, mediana_noite: float,
                      feriados: set, dias_ferias: set) -> str:
    """Constrói hipótese exploratória para um dia extremo sem atribuir causa."""
    pistas = []
    if data.month in (12, 1, 2, 3):
        pistas.append("mês frio")
    if data.dayofweek >= 5:
        pistas.append("fim de semana")
    if data.date() in feriados or data in dias_ferias:
        pistas.append("férias/feriado (proxy pelo calendário)")
    if "noite_kwh" in reg and mediana_noite > 0 and reg["noite_kwh"] >= 3 * mediana_noite:
        pistas.append("consumo noturno elevado")
    if "aquecimento_kwh" in reg and reg["kwh"] > 0 and reg["aquecimento_kwh"] / reg["kwh"] >= 0.25:
        pistas.append("forte peso de termoacumulador/AC")
    resumo = ", ".join(pistas) if pistas else "pico isolado"
    return f"Associa-se a {resumo}; mantido na série para investigação (não eliminar)."
