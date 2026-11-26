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
            "correlacao_pc1_fim_semana": float(scores.pc1.corr(fim_semana)),
            "correlacao_pc2_fim_semana": float(scores.pc2.corr(fim_semana))}


def _periodo(hora: int) -> str:
    """Traduz uma hora (0–23) para um período do dia em linguagem simples."""
    return ("de madrugada" if hora < 6 else "de manhã" if hora < 12 else "ao meio do dia"
            if hora < 16 else "ao fim da tarde" if hora < 20 else "à noite")


def _juntar(itens: list[str]) -> str:
    """Junta palavras em português: 'a', 'a e b', 'a, b e c'."""
    unicos = list(dict.fromkeys(itens))
    return unicos[0] if len(unicos) == 1 else ", ".join(unicos[:-1]) + " e " + unicos[-1]


def leitura_componentes(loadings: pd.DataFrame, variancia: list[float],
                        n_horas: int = 3) -> list[dict]:
    """Traduz cada componente para linguagem de consumo a partir dos loadings horários.

    Para cada PC: % de variância, as horas com maior peso positivo e negativo e
    frases "PC alto = …" / "PC baixo = …". O sinal de um PC é arbitrário.
    """
    leituras = []
    for i, coluna in enumerate(loadings.columns):
        pesos = loadings[coluna].astype(float)
        mais = [int(h) for h in pesos.sort_values(ascending=False).index[:n_horas]]
        menos = [int(h) for h in pesos.sort_values().index[:n_horas]]
        h_mais = _juntar([f"{h:02d}h" for h in mais])
        h_menos = _juntar([f"{h:02d}h" for h in menos])
        p_mais, p_menos = _juntar([_periodo(h) for h in mais]), _juntar([_periodo(h) for h in menos])
        leituras.append({
            "pc": f"PC{i + 1}", "variancia_pct": float(variancia[i]) * 100,
            "horas_mais": mais, "horas_menos": menos,
            "loadings": [float(v) for v in pesos.reindex(range(24)).fillna(0)],
            "alto": f"Dia que gasta mais {p_mais} ({h_mais}) e menos {p_menos} ({h_menos}).",
            "baixo": f"Dia que gasta mais {p_menos} ({h_menos}) e menos {p_mais} ({h_mais})."})
    return leituras


def resumo_grupos_pca(scores: pd.DataFrame, grupos: pd.Series) -> list[dict]:
    """Calcula a média de PC1/PC2 e o número de dias por grupo (ex.: tipo de dia, estação)."""
    tabela = scores[["pc1", "pc2"]].groupby(grupos.reindex(scores.index).values)
    resumo = tabela.mean().join(tabela.size().rename("n_dias"))
    return [{"grupo": str(g), "pc1_media": float(r.pc1), "pc2_media": float(r.pc2),
             "n_dias": int(r.n_dias)} for g, r in resumo.iterrows()]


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
