"""Representações não supervisionadas dos perfis horários diários."""
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE, trustworthiness as medir_trustworthiness
import numpy as np


def matriz_perfis(df: pd.DataFrame, min_cobertura: float) -> pd.DataFrame:
    """Constrói perfis dia × 24 horas normalizados por consumo diário."""
    hora = df["Global_active_power"].resample("h").mean()
    cobertura_hora = df["Global_active_power"].resample("h").count().div(60)
    matriz = hora.to_frame("valor").assign(data=lambda x: x.index.normalize(),
                                           hora=lambda x: x.index.hour)
    matriz = matriz.pivot(index="data", columns="hora", values="valor")
    cobertura_dia = cobertura_hora.resample("D").mean()
    matriz = matriz.reindex(columns=range(24)).dropna()
    matriz = matriz.loc[cobertura_dia.reindex(matriz.index).ge(min_cobertura)]
    matriz = matriz.loc[matriz.sum(axis=1) > 0]
    return matriz.div(matriz.sum(axis=1), axis=0).dropna()


def pca(perfis: pd.DataFrame) -> dict:
    """Calcula dois componentes, loadings e correlação do PC1 com fim de semana."""
    modelo = PCA(n_components=2)
    coordenadas = modelo.fit_transform(perfis)
    scores = pd.DataFrame(coordenadas, index=perfis.index, columns=["pc1", "pc2"])
    loadings = pd.DataFrame(modelo.components_.T, index=perfis.columns,
                            columns=["pc1_loading", "pc2_loading"])
    fim_semana = pd.Series(perfis.index.dayofweek >= 5, index=perfis.index, dtype=float)
    return {"scores": scores, "loadings": loadings,
            "variancia_explicada": modelo.explained_variance_ratio_.tolist(),
            "correlacao_pc1_fim_semana": float(scores.pc1.corr(fim_semana))}


def tsne(perfis: pd.DataFrame, seed: int, etapa: int) -> dict:
    """Gera três embeddings t-SNE reproduzíveis, sem interpretar distâncias."""
    if len(perfis) < 4:
        raise ValueError("t-SNE requer pelo menos quatro dias válidos.")
    rng = np.random.default_rng([seed, etapa])
    perplexidade = min(30.0, (len(perfis) - 1) / 3)
    saidas = {}
    for semente in rng.integers(0, 2**32 - 1, size=3):
        coord = TSNE(n_components=2, random_state=int(semente),
                     perplexity=perplexidade, init="pca", learning_rate="auto").fit_transform(perfis)
        saidas[int(semente)] = pd.DataFrame(coord, index=perfis.index, columns=["tsne1", "tsne2"])
    return saidas


def trustworthiness(perfis: pd.DataFrame, embeddings: dict) -> dict:
    """Calcula trustworthiness por seed para avaliar vizinhanças locais."""
    n_vizinhos = min(5, max(1, (len(perfis) - 1) // 2))
    return {seed: float(medir_trustworthiness(perfis, coord, n_neighbors=n_vizinhos))
            for seed, coord in embeddings.items()}
