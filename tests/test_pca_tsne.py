"""Testes de matrizes horárias e reduções dimensionais."""
import numpy as np
import pandas as pd
from lusoenergia.pca_tsne import matriz_perfis, pca, tsne, trustworthiness


def test_matriz_perfis_normaliza_dia_completo():
    """Devolve uma linha de 24 horas cuja soma de proporções é um."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(1440, 0.06)}, index=idx)
    matriz = matriz_perfis(df, 0.8)
    assert matriz.shape == (1, 24)
    assert np.isclose(matriz.sum(axis=1).iloc[0], 1.0)


def test_pca_devolve_variancia_loadings_e_correlacao():
    """Produz dois componentes e loadings horários."""
    rng = np.random.default_rng([107742, 21])
    idx = pd.date_range("2007-02-01", periods=14, freq="D")
    x = rng.uniform(0.1, 1.0, size=(14, 24))
    perfis = pd.DataFrame(x / x.sum(axis=1, keepdims=True), index=idx)
    res = pca(perfis)
    assert res["scores"].shape == (14, 2)
    assert res["loadings"].shape == (24, 2)
    assert len(res["variancia_explicada"]) == 2


def test_tsne_genera_tres_seeds_e_trustworthiness():
    """Produz três mapas e métricas locais sem assumir distâncias globais."""
    rng = np.random.default_rng([107742, 22])
    perfis = pd.DataFrame(rng.normal(size=(20, 5)),
                          index=pd.date_range("2007-02-01", periods=20, freq="D"))
    mapas = tsne(perfis, seed=107742, etapa=2)
    trusts = trustworthiness(perfis, mapas)
    assert len(mapas) == 3
    assert all(mapa.shape == (20, 2) for mapa in mapas.values())
    assert set(trusts) == set(mapas)
    assert all(0 <= valor <= 1 for valor in trusts.values())
