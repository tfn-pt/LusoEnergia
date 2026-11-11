"""Métricas e simulações para a pergunta livre de ausências."""
import math
import hashlib
import json
from pathlib import Path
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
                                           "fracao_media_min", "fracao_p95_episodio"])


def _guardar_episodio(said, inicio, fim, n_dias, razoes, cfg):
    """Regista p95 da razão; interpretação a reconfirmar contra o v4."""
    if n_dias < cfg["n_min_dias"]:
        return
    p95 = float(pd.Series(razoes).quantile(0.95))
    if p95 <= cfg["p95_max"]:
        said.append({"inicio": inicio, "fim": fim, "n_dias": n_dias,
                     "fracao_media_min": float(min(razoes)),
                     "fracao_p95_episodio": p95})


def gerar_ausencia(diario: pd.DataFrame, inicio, L: int, leak_min: int,
                   rng) -> pd.DataFrame:
    """Gera consumo diário sintético pela noite própria e leak médio aproximado.

    O v4 repete o perfil minuto a minuto; com o contrato agregado, o leak usa
    a taxa média diária. A interpretação é «(v4, a reconfirmar)».
    """
    if L < 1 or leak_min < 0 or leak_min >= 720:
        raise ValueError("L tem de ser positivo e leak_min tem de pertencer a [0, 720).")
    inicio = pd.Timestamp(inicio).normalize()
    datas = pd.date_range(inicio, periods=L, freq="D")
    if not datas.isin(diario.index).all():
        raise ValueError("O intervalo sintético tem de existir no diário.")
    saida = diario.copy()
    amostra = diario.loc[datas]
    taxa_noite = amostra["noite_kwh"].div(360)
    taxa_dia = amostra["kwh"].div(1440)
    saida.loc[datas, "kwh"] = (taxa_noite * 1440 + leak_min * (taxa_dia - taxa_noite)).clip(lower=0)
    saida.attrs["leak_inicio_minuto"] = int(rng.integers(480, 1200 - leak_min))
    return saida


def ensaiar_injecao(diario: pd.DataFrame, cfg: dict, inicio, L: int,
                    leak_min: int, rng) -> dict:
    """Avalia deteção de um intervalo sintético contra a sua etiqueta conhecida."""
    sintetico = gerar_ausencia(diario, inicio, L, leak_min, rng)
    episodios = detetar_episodios(sintetico, cfg)
    datas = pd.date_range(pd.Timestamp(inicio).normalize(), periods=L, freq="D")
    intersecao = [max(0, (min(pd.Timestamp(e.fim), datas[-1]) -
                          max(pd.Timestamp(e.inicio), datas[0])).days + 1)
                  for e in episodios.itertuples(index=False)]
    ref = referencia_normal(diario).loc[datas, "ref_kwh"]
    fracao = float((sintetico.loc[datas, "kwh"] / ref).mean())
    return {"fracao_normal": fracao,
            "detetada": bool(intersecao and max(intersecao) >= L / 2),
            "inicio": datas[0], "fim": datas[-1], "leak_min": leak_min}


def recall_por_fracao(ensaios: pd.DataFrame) -> list[dict]:
    """Resume deteções por fração do normal, com intervalo de Wilson 95%."""
    linhas = []
    for fracao, grupo in ensaios.groupby("fracao_normal", sort=True):
        n = len(grupo)
        k = int(grupo["detetada"].astype(bool).sum())
        inferior, superior = wilson(k, n)
        linhas.append({"fracao_normal": float(fracao), "k": k, "n": n,
                       "recall": k / n if n else float("nan"),
                       "ic95_inferior": inferior, "ic95_superior": superior})
    return linhas


def escrever_ledger(caminho: str | Path, cfg: dict,
                    ensaios: pd.DataFrame) -> dict:
    """Escreve ledger de recall por fração e hash da configuração."""
    config_json = json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str)
    ledger = {"config_hash": hashlib.sha256(config_json.encode("utf-8")).hexdigest(),
              "recall_por_fracao": recall_por_fracao(ensaios)}
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho).write_text(json.dumps(ledger, sort_keys=True, indent=2), encoding="utf-8")
    return ledger
