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
