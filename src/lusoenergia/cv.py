"""Validação temporal e pipelines de previsão sem fuga."""
from sklearn.feature_selection import SelectFromModel, SelectKBest, RFE, f_regression
from sklearn.linear_model import LassoCV, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit
import numpy as np
import pandas as pd


def make_pipeline(metodo: str, k: int, n_splits: int = 5) -> Pipeline:
    """Cria escala, selecção univariada e regressão dentro de um Pipeline."""
    if k < 1:
        raise ValueError("k tem de ser positivo.")
    seletores = {"filter": SelectKBest(score_func=f_regression, k=k),
                 "rfe": RFE(estimator=Ridge(), n_features_to_select=k),
                 "lasso": SelectFromModel(LassoCV(cv=TimeSeriesSplit(n_splits=n_splits), max_iter=10000),
                                            threshold=-np.inf, max_features=k)}
    if metodo not in seletores:
        raise ValueError("metodo tem de ser 'filter', 'rfe' ou 'lasso'.")
    return Pipeline([("scaler", StandardScaler()), ("selection", seletores[metodo]),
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
        modelo = make_pipeline(metodo, min(k, X.shape[1]),
                               cfg["previsao"]["n_splits"]).fit(x_treino, y_treino)
        baseline = y.shift(cfg["previsao"]["baseline_lag"]).reindex(y_teste.index)
        escala = np.abs(np.diff(y_treino)).mean()
        for nome, previsto in [(f"ridge_{metodo}", modelo.predict(x_teste)),
                               ("baseline_lag", baseline.to_numpy())]:
            mae = mean_absolute_error(y_teste, previsto)
            resultados.append({"dobra": dobra, "modelo": nome, "mae": mae,
                               "rmse": mean_squared_error(y_teste, previsto) ** 0.5,
                               "mase": mae / escala if escala else float("nan")})
    return pd.DataFrame(resultados)


def prever_tss(X: pd.DataFrame, y: pd.Series, cfg: dict,
               metodo: str, k: int) -> pd.DataFrame:
    """Gera previsões fora da amostra por dobra para gráfico previsto/real."""
    validas = X.notna().all(axis=1) & y.notna()
    Xv, yv = X.loc[validas], y.loc[validas]
    cv = TimeSeriesSplit(n_splits=cfg["previsao"]["n_splits"],
                         gap=cfg["previsao"]["gap"])
    linhas = []
    for dobra, (treino, teste) in enumerate(cv.split(Xv), start=1):
        modelo = make_pipeline(metodo, min(k, X.shape[1]),
                               cfg["previsao"]["n_splits"])
        modelo.fit(Xv.iloc[treino], yv.iloc[treino])
        for data, real, previsto in zip(yv.index[teste], yv.iloc[teste],
                                        modelo.predict(Xv.iloc[teste])):
            baseline = y.shift(cfg["previsao"]["baseline_lag"]).loc[data]
            linhas.append({"data": data, "real": float(real),
                           "previsto": float(previsto), "baseline": float(baseline),
                           "dobra": dobra})
    return pd.DataFrame(linhas)


def selecoes_tss(X: pd.DataFrame, y: pd.Series, cfg: dict,
                 metodos: tuple[str, ...], k: int) -> pd.DataFrame:
    """Regista variáveis escolhidas por método e dobra temporal, sem fuga."""
    validas = X.notna().all(axis=1) & y.notna()
    Xv, yv = X.loc[validas], y.loc[validas]
    cv = TimeSeriesSplit(n_splits=cfg["previsao"]["n_splits"],
                         gap=cfg["previsao"]["gap"])
    linhas = []
    for dobra, (treino, _) in enumerate(cv.split(Xv), start=1):
        for metodo in metodos:
            modelo = make_pipeline(metodo, min(k, X.shape[1]),
                                   cfg["previsao"]["n_splits"]).fit(
                Xv.iloc[treino], yv.iloc[treino])
            selecionadas = modelo.named_steps["selection"].get_support()
            linhas.extend({"variavel": nome, "dobra": dobra, "metodo": metodo,
                           "selecionada": bool(flag)}
                          for nome, flag in zip(X.columns, selecionadas))
    return pd.DataFrame(linhas)


def estabilidade(selecoes: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Marca estabilidade com frequência >=4/5 em pelo menos dois métodos."""
    freq = selecoes.groupby(["variavel", "metodo"])["selecionada"].sum()
    limiar = cfg["previsao"]["n_splits"] - 1
    estaveis = freq[freq >= limiar].groupby("variavel").size()
    saida = selecoes.copy()
    saida["freq_dobras"] = [int(freq.loc[(v, m)]) for v, m in
                            zip(saida["variavel"], saida["metodo"])]
    saida["escolhida"] = saida["variavel"].map(estaveis).fillna(0).ge(2)
    return saida


def delta_mae_submedicoes(X: pd.DataFrame, y: pd.Series, cfg: dict,
                          metodo: str, k: int) -> pd.DataFrame:
    """Compara MAE por dobra com e sem as três submedidas defasadas."""
    remover = [c for c in ("cozinha_lag1", "lavandaria_lag1", "aquecimento_lag1")
               if c in X.columns]
    if len(remover) != 3:
        raise ValueError("X tem de conter as três submedidas defasadas.")
    validas = X.notna().all(axis=1) & y.notna()
    Xv, yv = X.loc[validas], y.loc[validas]
    cv = TimeSeriesSplit(n_splits=cfg["previsao"]["n_splits"],
                         gap=cfg["previsao"]["gap"])
    linhas = []
    for dobra, (treino, teste) in enumerate(cv.split(Xv), start=1):
        maes = []
        for dados in (Xv, Xv.drop(columns=remover)):
            modelo = make_pipeline(metodo, min(k, dados.shape[1]),
                                   cfg["previsao"]["n_splits"])
            modelo.fit(dados.iloc[treino], yv.iloc[treino])
            maes.append(mean_absolute_error(yv.iloc[teste], modelo.predict(dados.iloc[teste])))
        linhas.append({"dobra": dobra, "mae_com": maes[0], "mae_sem": maes[1],
                       "delta_mae": maes[1] - maes[0]})
    return pd.DataFrame(linhas)


_NOMES_VARIAVEIS = {
    "lag1": "Consumo de ontem",
    "lag2": "Consumo de há 2 dias",
    "lag7": "Consumo há 7 dias",
    "media7": "Média dos últimos 7 dias",
    "desvio7": "Variabilidade (7 dias)",
    "dia_semana": "Dia da semana",
    "fim_semana": "Fim de semana",
    "feriado_fr": "Feriado nacional",
    "ferias_zonaC": "Férias escolares",
    "mes_sin": "Época do ano (seno)",
    "mes_cos": "Época do ano (cosseno)",
    "cozinha_lag1": "Cozinha de ontem (Submedição 1)",
    "lavandaria_lag1": "Lavandaria de ontem (Submedição 2)",
    "aquecimento_lag1": "Aquecimento/água de ontem (Submedição 3)",
    "noite_lag1": "Consumo noturno de ontem",
    "tensao_media_lag1": "Tensão média de ontem",
}


def top_variaveis(X: pd.DataFrame, y: pd.Series, cfg: dict, n: int = 5) -> list[dict]:
    """Calcula as n variáveis com maior efeito médio estandardizado nas dobras."""
    validas = X.notna().all(axis=1) & y.notna()
    Xv, yv = X.loc[validas], y.loc[validas]
    cv = TimeSeriesSplit(n_splits=cfg["previsao"]["n_splits"], gap=cfg["previsao"]["gap"])
    coefs = np.zeros(X.shape[1], dtype=float)
    dobras = 0
    for treino, _ in cv.split(Xv):
        modelo = make_pipeline("filter", X.shape[1], cfg["previsao"]["n_splits"])
        modelo.fit(Xv.iloc[treino], yv.iloc[treino])
        coefs += modelo.named_steps["model"].coef_
        dobras += 1
    media = coefs / max(1, dobras)
    ordem = np.argsort(np.abs(media))[::-1][:n]
    return [{"variavel": str(X.columns[i]),
             "nome": _NOMES_VARIAVEIS.get(X.columns[i], str(X.columns[i])),
             "efeito": float(media[i]), "efeito_abs": float(abs(media[i])),
             "direcao": "aumenta" if media[i] >= 0 else "reduz"} for i in ordem]
