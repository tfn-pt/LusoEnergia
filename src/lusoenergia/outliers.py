"""Sinalização robusta de valores extremos, sem eliminar observações."""
import pandas as pd


def iqr_flags(serie: pd.Series, k: float = 1.5) -> pd.Series:
    """Marca observações fora de 1,5 IQR para investigação, sem as remover."""
    q1, q3 = serie.quantile([0.25, 0.75])
    amplitude = q3 - q1
    return ((serie < q1 - k * amplitude) | (serie > q3 + k * amplitude)).fillna(False)
