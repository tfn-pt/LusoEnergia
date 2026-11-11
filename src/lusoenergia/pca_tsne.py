"""Representações não supervisionadas dos perfis horários diários."""
import pandas as pd
from sklearn.decomposition import PCA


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
