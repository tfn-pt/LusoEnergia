"""Validação temporal e pipelines de previsão sem fuga."""
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit
import numpy as np
import pandas as pd


def make_pipeline(metodo: str, k: int) -> Pipeline:
    """Cria escala, selecção univariada e regressão dentro de um Pipeline."""
    if metodo != "filter":
        raise ValueError("Na W3, metodo tem de ser 'filter'.")
    if k < 1:
        raise ValueError("k tem de ser positivo.")
    return Pipeline([("scaler", StandardScaler()),
                     ("selection", SelectKBest(score_func=f_regression, k=k)),
                     ("model", Ridge())])


def avaliar_tss(X: pd.DataFrame, y: pd.Series, cfg: dict,
                metodo: str, k: int) -> pd.DataFrame:
    """Avalia ridge e baseline lag-configurado por TimeSeriesSplit."""
    validas = X.notna().all(axis=1) & y.notna()
    X_valido, y_valido = X.loc[validas], y.loc[validas]
    cv = TimeSeriesSplit(n_splits=cfg["previsao"]["n_splits"],
                         gap=cfg["previsao"]["gap"])
    resultados = []
    for dobra, (treino, teste) in enumerate(cv.split(X_valido), start=1):
        x_treino, x_teste = X_valido.iloc[treino], X_valido.iloc[teste]
        y_treino, y_teste = y_valido.iloc[treino], y_valido.iloc[teste]
        modelo = make_pipeline(metodo, min(k, X.shape[1])).fit(x_treino, y_treino)
        baseline = y.shift(cfg["previsao"]["baseline_lag"]).reindex(y_teste.index)
        escala = np.abs(np.diff(y_treino)).mean()
        for nome, previsto in [("ridge_filter", modelo.predict(x_teste)),
                               ("baseline_lag", baseline.to_numpy())]:
            mae = mean_absolute_error(y_teste, previsto)
            resultados.append({"dobra": dobra, "modelo": nome, "mae": mae,
                               "rmse": mean_squared_error(y_teste, previsto) ** 0.5,
                               "mase": mae / escala if escala else float("nan")})
    return pd.DataFrame(resultados)
