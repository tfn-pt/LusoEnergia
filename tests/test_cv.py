"""Testes de pipelines temporais sem pré-ajuste fora das dobras."""
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.model_selection import TimeSeriesSplit
from lusoenergia.cv import (make_pipeline, avaliar_tss, selecoes_tss,
                            estabilidade, delta_mae_submedicoes, prever_tss,
                            top_variaveis)


def test_make_pipeline_ajusta_transformacoes_e_modelo():
    """Mantém escala, filtro e regressão dentro do estimador composto."""
    rng = np.random.default_rng([107742, 31])
    X = pd.DataFrame(rng.normal(size=(30, 4)))
    y = X[0] * 2 + rng.normal(size=30) * 0.1
    modelo = make_pipeline("filter", k=2)
    assert isinstance(modelo, Pipeline)
    modelo.fit(X.iloc[:20], y.iloc[:20])
    assert modelo.named_steps["selection"].get_support().sum() == 2
    assert modelo.predict(X.iloc[20:]).shape == (10,)


def test_make_pipeline_tem_filter_rfe_e_lasso_dentro_do_pipeline():
    """Inclui cada estratégia de seleção no Pipeline ajustado por dobra."""
    rng = np.random.default_rng([107742, 32])
    X = pd.DataFrame(rng.normal(size=(60, 4)))
    y = 2 * X[0] - X[1] + rng.normal(size=60) * 0.01
    for metodo in ("filter", "rfe", "lasso"):
        pipeline = make_pipeline(metodo, 2)
        pipeline.fit(X.iloc[:40], y.iloc[:40])
        assert isinstance(pipeline, Pipeline)
        assert "selection" in pipeline.named_steps
        assert pipeline.predict(X.iloc[40:]).shape == (20,)
        if metodo == "lasso":
            assert isinstance(pipeline.named_steps["selection"].estimator.cv, TimeSeriesSplit)


def test_avaliar_tss_compara_modelo_e_baseline_em_cinco_dobras():
    """Avalia cinco dobras cronológicas e reporta MAE, RMSE e MASE."""
    idx = pd.date_range("2007-02-01", periods=60, freq="D")
    X = pd.DataFrame({"lag": np.arange(60, dtype=float),
                      "cal": np.sin(np.arange(60))}, index=idx)
    y = pd.Series(np.arange(60, dtype=float) * 0.7, index=idx)
    cfg = {"previsao": {"n_splits": 5, "gap": 0, "baseline_lag": 7}}
    res = avaliar_tss(X, y, cfg, metodo="filter", k=1)
    assert len(res) == 10
    assert set(res.modelo) == {"ridge_filter", "baseline_lag"}
    assert {"mae", "rmse", "mase"}.issubset(res.columns)


def test_selecoes_tss_regista_variavel_dobra_e_metodo():
    """Guarda decisões dos três métodos em cada dobra temporal."""
    rng = np.random.default_rng([107742, 33])
    idx = pd.date_range("2007-02-01", periods=60, freq="D")
    X = pd.DataFrame(rng.normal(size=(60, 4)), index=idx, columns=list("abcd"))
    y = 3 * X["a"] + rng.normal(size=60) * 0.01
    cfg = {"previsao": {"n_splits": 5, "gap": 0}}
    tabela = selecoes_tss(X, y, cfg, ("filter", "rfe", "lasso"), 2)
    assert len(tabela) == 60
    assert set(tabela.columns) == {"variavel", "dobra", "metodo", "selecionada"}


def test_estabilidade_requer_quatro_dobras_em_dois_metodos():
    """Marca uma variável apenas com frequência suficiente em dois métodos."""
    linhas = []
    for variavel, metodo, n in [("a", "filter", 5), ("a", "rfe", 4),
                                ("a", "lasso", 1), ("b", "filter", 5),
                                ("b", "rfe", 1), ("b", "lasso", 1)]:
        for dobra in range(1, 6):
            linhas.append({"variavel": variavel, "metodo": metodo,
                           "dobra": dobra, "selecionada": dobra <= n})
    cfg = {"previsao": {"n_splits": 5}}
    resultado = estabilidade(pd.DataFrame(linhas), cfg)
    assert resultado.loc[resultado.variavel == "a", "escolhida"].all()
    assert not resultado.loc[resultado.variavel == "b", "escolhida"].any()


def test_delta_mae_compara_com_e_sem_tres_submedidas():
    """Calcula a diferença de MAE em cinco dobras temporais idênticas."""
    rng = np.random.default_rng([107742, 34])
    idx = pd.date_range("2007-02-01", periods=60, freq="D")
    X = pd.DataFrame(rng.normal(size=(60, 5)), index=idx,
                     columns=["lag1", "cozinha_lag1", "lavandaria_lag1",
                              "aquecimento_lag1", "mes_sin"])
    y = X["cozinha_lag1"] * 3 + rng.normal(size=60) * 0.1
    cfg = {"previsao": {"n_splits": 5, "gap": 0}}
    resultado = delta_mae_submedicoes(X, y, cfg, "filter", 3)
    assert len(resultado) == 5
    assert np.isfinite(resultado["delta_mae"]).all()


def test_prever_tss_devolve_previsoes_fora_da_amostra():
    """Gera real, modelo e baseline apenas nas datas de teste cronológicas."""
    idx = pd.date_range("2007-02-01", periods=60, freq="D")
    X = pd.DataFrame({"lag": np.arange(60, dtype=float)}, index=idx)
    y = pd.Series(np.arange(60, dtype=float), index=idx)
    cfg = {"previsao": {"n_splits": 5, "gap": 0, "baseline_lag": 7}}
    previsoes = prever_tss(X, y, cfg, "filter", 1)
    assert len(previsoes) == 50
    assert {"data", "real", "previsto", "baseline"}.issubset(previsoes.columns)
    assert previsoes["data"].min() > idx[0]


def test_top_variaveis_devolve_tres_mais_influentes():
    """Ordena variáveis por efeito absoluto estandardizado sem fuga."""
    rng = np.random.default_rng([107742, 35])
    idx = pd.date_range("2007-02-01", periods=60, freq="D")
    X = pd.DataFrame(rng.normal(size=(60, 5)), index=idx,
                     columns=["lag1", "lag2", "lag7", "media7", "desvio7"])
    y = 4.0 * X["lag1"] - 2.5 * X["lag7"] + 0.1 * X["lag2"] + rng.normal(scale=0.05, size=60)
    cfg = {"previsao": {"n_splits": 5, "gap": 0}}
    top = top_variaveis(X, y, cfg, n=3)
    assert len(top) == 3
    assert top[0]["variavel"] == "lag1"
    assert top[1]["variavel"] == "lag7"
    assert top[0]["direcao"] == "aumenta" and top[1]["direcao"] == "reduz"
