"""Testes de pipelines temporais sem pré-ajuste fora das dobras."""
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from lusoenergia.cv import make_pipeline, avaliar_tss


def test_make_pipeline_ajusta_transformacoes_e_modelo():
    """Mantém escala, filtro e regressão dentro do estimador composto."""
    rng = np.random.default_rng(107742)
    X = pd.DataFrame(rng.normal(size=(30, 4)))
    y = X[0] * 2 + rng.normal(size=30) * 0.1
    modelo = make_pipeline("filter", k=2)
    assert isinstance(modelo, Pipeline)
    modelo.fit(X.iloc[:20], y.iloc[:20])
    assert modelo.named_steps["selection"].get_support().sum() == 2
    assert modelo.predict(X.iloc[20:]).shape == (10,)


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
