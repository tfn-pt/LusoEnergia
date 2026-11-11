"""Testes de sinalização sem remoção de valores."""
import pandas as pd
from lusoenergia.outliers import iqr_flags


def test_iqr_flags_sinaliza_sem_alterar_serie():
    """Marca o extremo superior e preserva a série de entrada."""
    serie = pd.Series([1, 2, 2, 3, 4, 100], dtype="float64")
    sinalizados = iqr_flags(serie)
    assert sinalizados.tolist() == [False, False, False, False, False, True]
    assert serie.iloc[-1] == 100
