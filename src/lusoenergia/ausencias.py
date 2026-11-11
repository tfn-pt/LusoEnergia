"""Métricas e simulações para a pergunta livre de ausências."""
import math
import pandas as pd


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Calcula intervalo de Wilson para uma proporção binomial."""
    if n < 0 or k < 0 or k > n:
        raise ValueError("Requer 0 <= k <= n.")
    if n == 0:
        return (float("nan"), float("nan"))
    proporcao = k / n
    denominador = 1 + z**2 / n
    centro = (proporcao + z**2 / (2 * n)) / denominador
    margem = z * math.sqrt(proporcao * (1-proporcao)/n + z**2/(4*n**2)) / denominador
    return centro - margem, centro + margem


def referencia_normal(diario: pd.DataFrame) -> pd.DataFrame:
    """Estima referência mediana centrada de 91 dias em dois passos."""
    primeira = diario[["kwh"]].rolling(91, center=True, min_periods=1).median()
    segunda = primeira.rolling(91, center=True, min_periods=1).median()
    return segunda.rename(columns={"kwh": "ref_kwh"})


def detetar_episodios(diario: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Detecta episódios; p95 da razão a reconfirmar contra o v4."""
    ref = referencia_normal(diario)
    ratio_media = diario["kwh"].div(ref["ref_kwh"])
    aus = cfg["ausencias"]
    candidato = ratio_media.le(aus["razao_media_max"])
    episodios, inicio, ultimo, contagem, ratios = [], None, None, 0, []
    tolerancia = aus["tolerancia_dias"] + 1
    for data, baixo in candidato.items():
        separar = inicio is not None and (data - ultimo).days > tolerancia
        if separar:
            _guardar_episodio(episodios, inicio, ultimo, contagem, ratios, aus)
            inicio, ultimo, contagem, ratios = None, None, 0, []
        if baixo:
            inicio = data if inicio is None else inicio
            ultimo, contagem = data, contagem + 1
            ratios.append(float(ratio_media.loc[data]))
    if inicio is not None and contagem >= aus["n_min_dias"]:
        _guardar_episodio(episodios, inicio, ultimo, contagem, ratios, aus)
    return pd.DataFrame(episodios, columns=["inicio", "fim", "n_dias",
                                           "fracao_media_min", "fracao_p95_min"])


def _guardar_episodio(said, inicio, fim, n_dias, razoes, cfg):
    """Regista p95 da razão; interpretação a reconfirmar contra o v4."""
    if n_dias < cfg["n_min_dias"]:
        return
    p95 = float(pd.Series(razoes).quantile(0.95))
    if p95 <= cfg["p95_max"]:
        said.append({"inicio": inicio, "fim": fim, "n_dias": n_dias,
                     "fracao_media_min": float(min(razoes)), "fracao_p95_min": p95})
