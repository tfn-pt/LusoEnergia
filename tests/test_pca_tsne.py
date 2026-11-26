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


def test_leitura_componentes_traduz_loadings_em_horas():
    """Um PC que pesa a noite contra o meio do dia é lido como tal."""
    from lusoenergia.pca_tsne import leitura_componentes
    pesos = np.zeros(24)
    pesos[[20, 21, 22]] = [0.3, 0.5, 0.2]
    pesos[[12, 13, 14]] = [-0.2, -0.5, -0.3]
    loadings = pd.DataFrame({"pc1_loading": pesos}, index=range(24))
    leitura = leitura_componentes(loadings, [0.25])[0]
    assert leitura["pc"] == "PC1" and np.isclose(leitura["variancia_pct"], 25.0)
    assert leitura["horas_mais"][0] == 21 and leitura["horas_menos"][0] == 13
    assert "à noite" in leitura["alto"] and "ao meio do dia" in leitura["baixo"].split(" e menos")[0]
    assert len(leitura["loadings"]) == 24


def test_resumo_grupos_pca_calcula_medias_por_grupo():
    """Médias e contagem por grupo saem exatas num caso conhecido."""
    from lusoenergia.pca_tsne import resumo_grupos_pca
    idx = pd.date_range("2007-02-01", periods=4, freq="D")
    scores = pd.DataFrame({"pc1": [1.0, 3.0, -1.0, -3.0], "pc2": [0.0, 2.0, 0.0, -2.0]}, index=idx)
    grupos = pd.Series(["a", "a", "b", "b"], index=idx)
    resumo = {r["grupo"]: r for r in resumo_grupos_pca(scores, grupos)}
    assert resumo["a"]["pc1_media"] == 2.0 and resumo["b"]["pc2_media"] == -1.0
    assert resumo["a"]["n_dias"] == 2


def test_pca_devolve_correlacao_do_pc2_com_fim_de_semana():
    """O dicionário do PCA inclui a correlação do PC2 com o fim de semana, entre -1 e 1."""
    rng = np.random.default_rng([107742, 23])
    idx = pd.date_range("2007-02-01", periods=14, freq="D")
    x = rng.uniform(0.1, 1.0, size=(14, 24))
    res = pca(pd.DataFrame(x / x.sum(axis=1, keepdims=True), index=idx))
    assert -1 <= res["correlacao_pc2_fim_semana"] <= 1
