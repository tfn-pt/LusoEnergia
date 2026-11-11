"""Testes de pipelines temporais sem pré-ajuste fora das dobras."""
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from lusoenergia.cv import make_pipeline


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
