"""Validação temporal e pipelines de previsão sem fuga."""
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def make_pipeline(metodo: str, k: int) -> Pipeline:
    """Cria escala, selecção univariada e regressão dentro de um Pipeline."""
    if metodo != "filter":
        raise ValueError("Na W3, metodo tem de ser 'filter'.")
    if k < 1:
        raise ValueError("k tem de ser positivo.")
    return Pipeline([("scaler", StandardScaler()),
                     ("selection", SelectKBest(score_func=f_regression, k=k)),
                     ("model", Ridge())])
