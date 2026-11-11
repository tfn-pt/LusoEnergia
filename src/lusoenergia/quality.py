"""Tratamento de lacunas, auditoria de missing e contratos de qualidade."""
import json
import pandas as pd
from lusoenergia.config import raiz_do_repo


def gap_runs(serie_nan: pd.Series) -> pd.DataFrame:
    """Identifica sequências contínuas de NaNs com início, fim e duração em min."""
    is_na = serie_nan.isna()
    gaps = []
    em_gap = False
    ini = None

    for ts, val in is_na.items():
        if val and not em_gap:
            em_gap = True
            ini = ts
        elif not val and em_gap:
            em_gap = False
            duracao = int((ts - ini).total_seconds() / 60)
            gaps.append({"inicio": str(ini), "fim": str(ts), "duracao_min": duracao})

    if em_gap:
        duracao = int((serie_nan.index[-1] - ini).total_seconds() / 60) + 1
        gaps.append({"inicio": str(ini), "fim": str(serie_nan.index[-1]), "duracao_min": duracao})

    return pd.DataFrame(gaps) if gaps else pd.DataFrame(columns=["inicio", "fim", "duracao_min"])


def classificar_lacunas(df_gaps: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Classifica lacunas nos 3 escalões (<=5min, 5min-6h, >6h)."""
    if df_gaps.empty:
        return df_gaps

    ffill_limit = cfg["qualidade"]["ffill_max_min"]
    falha_min = cfg["qualidade"]["falha_medicao_min"]

    def atribuir_escalao(dur: int) -> int:
        if dur <= ffill_limit:
            return 1
        if dur <= falha_min:
            return 2
        return 3

    df_res = df_gaps.copy()
    df_res["escalao"] = df_res["duracao_min"].apply(atribuir_escalao)
    return df_res


def aplicar_limpeza(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Aplica ffill(limit=5) apenas para o escalão 1 (sem interpolar o futuro)."""
    limite = cfg["qualidade"]["ffill_max_min"]
    return df.ffill(limit=limite)


def janela_medidas(df: pd.DataFrame, cfg: dict) -> dict:
    """Gera o dicionário da auditoria e grava results/janela_medidas.json."""
    n_linhas = len(df)
    missing_tot = float(df["Global_active_power"].isna().mean() * 100)
    missing_por_var = {c: float(df[c].isna().mean() * 100) for c in df.columns}

    gaps = gap_runs(df["Global_active_power"])
    if not gaps.empty:
        maior = gaps.sort_values("duracao_min", ascending=False).iloc[0]
        maior_gap = {"inicio": maior["inicio"], "fim": maior["fim"], "duracao_min": int(maior["duracao_min"])}
    else:
        maior_gap = {"inicio": None, "fim": None, "duracao_min": 0}

    # Dias sem leituras nenhumas
    dias_sem_leituras = int((df["Global_active_power"].resample("D").count() == 0).sum())
    missing_por_mes = (df["Global_active_power"].isna().resample("ME").mean() * 100).to_dict()
    missing_por_mes = {str(k)[:7]: round(v, 2) for k, v in missing_por_mes.items()}

    res = {
        "n_linhas": n_linhas,
        "missing_total_pct": round(missing_tot, 3),
        "missing_por_variavel_pct": missing_por_var,
        "maior_lacuna": maior_gap,
        "dias_sem_leituras": dias_sem_leituras,
        "missing_por_mes": missing_por_mes
    }

    caminho = raiz_do_repo() / "results" / "janela_medidas.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)

    return res
