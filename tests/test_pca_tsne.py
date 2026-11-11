"""Testes de matrizes horárias e reduções dimensionais."""
import numpy as np
import pandas as pd
from lusoenergia.pca_tsne import matriz_perfis


def test_matriz_perfis_normaliza_dia_completo():
    """Devolve uma linha de 24 horas cuja soma de proporções é um."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(1440, 0.06)}, index=idx)
    matriz = matriz_perfis(df, 0.8)
    assert matriz.shape == (1, 24)
    assert np.isclose(matriz.sum(axis=1).iloc[0], 1.0)
