"""Tratamento de lacunas, auditoria de missing e contratos de qualidade."""
import json
import pandas as pd
from lusoenergia.config import raiz_do_repo


def gap_runs(serie_nan: pd.Series) -> pd.DataFrame:
    """Identifica sequ?ncias de NaN e devolve in?cio, fim inclusivo e dura??o."""
    mascara = serie_nan.isna()
    grupos = mascara.ne(mascara.shift(fill_value=False)).cumsum()
    lacunas = []
    for _, bloco in serie_nan[mascara].groupby(grupos[mascara]):
        inicio, fim = bloco.index[0], bloco.index[-1]
        lacunas.append({"inicio": inicio, "fim": fim,
                       "duracao_min": int(len(bloco))})
    return pd.DataFrame(lacunas, columns=["inicio", "fim", "duracao_min"])

def classificar_lacunas(df_gaps: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Classifica lacunas, cobertura di?ria e exclus?o de falhas das m?dias."""
    if df_gaps.empty:
        return df_gaps.assign(escalao=pd.Series(dtype="int64"),
                              falha_medicao=pd.Series(dtype="bool"),
                              excluir_media=pd.Series(dtype="bool"))
    limite = cfg["qualidade"]["ffill_max_min"]
    falha = cfg["qualidade"]["falha_medicao_min"]
    cobertura_min = cfg["qualidade"]["cobertura_diaria_min"]
    faltas = {}
    dias_por_lacuna = []
    for linha in df_gaps.itertuples(index=False):
        inicio, fim = pd.Timestamp(linha.inicio), pd.Timestamp(linha.fim)
        dias = pd.date_range(inicio.normalize(), fim.normalize(), freq="D")
        dias_por_lacuna.append(dias)
        for dia in dias:
            a = max(inicio, dia)
            b = min(fim, dia + pd.Timedelta(days=1) - pd.Timedelta(minutes=1))
            faltas[dia] = faltas.get(dia, 0) + int((b-a).total_seconds()/60) + 1
    res = df_gaps.copy()
    res["escalao"] = [1 if d <= limite else 2 if d <= falha else 3 for d in res.duracao_min]
    res["falha_medicao"] = res["escalao"].eq(3)
    res["excluir_media"] = res["falha_medicao"]
    res["acao"] = res.escalao.map({1: "ffill", 2: "manter_nan", 3: "falha_medicao"})
    res["cobertura_min_dia"] = [min(1-faltas[d]/1440 for d in dias) for dias in dias_por_lacuna]
    res["dia_conta"] = res["cobertura_min_dia"] >= cobertura_min
    return res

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
