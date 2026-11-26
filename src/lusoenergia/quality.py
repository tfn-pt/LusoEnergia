"""Tratamento de lacunas, auditoria de missing e contratos de qualidade."""
import json
import pandas as pd
from lusoenergia.config import raiz_do_repo


def gap_runs(serie_nan: pd.Series) -> pd.DataFrame:
    """Identifica sequências de NaN e devolve início, fim inclusivo e duração."""
    mascara = serie_nan.isna()
    grupos = mascara.ne(mascara.shift(fill_value=False)).cumsum()
    lacunas = []
    for _, bloco in serie_nan[mascara].groupby(grupos[mascara]):
        inicio, fim = bloco.index[0], bloco.index[-1]
        lacunas.append({"inicio": inicio, "fim": fim,
                       "duracao_min": int(len(bloco))})
    return pd.DataFrame(lacunas, columns=["inicio", "fim", "duracao_min"])


def missing_por_dia(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula a percentagem média de valores ausentes por dia."""
    serie = df.isna().resample("D").mean().mean(axis=1).mul(100)
    return serie.rename("missing_pct").to_frame()


def missing_calendario(df: pd.DataFrame) -> pd.DataFrame:
    """Resume cada dia: minutos sem leitura, % em falta e estado em linguagem simples.

    Um minuto conta como "sem leitura" se pelo menos uma variável estiver em falta.
    Estados: "completo" (0%), "parcial" (>0% e <100%) e "sem_leituras" (100%).
    """
    em_falta = df.isna().any(axis=1)
    minutos = em_falta.resample("D").sum().astype(int)
    total = em_falta.resample("D").size()
    pct = minutos.div(total.where(total > 0)).fillna(1.0).mul(100)
    estado = pd.Series("parcial", index=pct.index)
    estado[pct.eq(0)] = "completo"
    estado[pct.ge(100)] = "sem_leituras"
    return pd.DataFrame({"min_em_falta": minutos, "pct": pct, "estado": estado})


def variaveis_falham_juntas(df: pd.DataFrame) -> bool:
    """Indica se, em todos os minutos, as variáveis falham todas ao mesmo tempo."""
    mascara = df.isna()
    return bool((mascara.all(axis=1) | ~mascara.any(axis=1)).all())


def consultar_falhas_dia(df: pd.DataFrame, dia: str) -> pd.DataFrame:
    """Devolve lacunas de potência activa que intersectam o dia consultado."""
    lacunas = gap_runs(df["Global_active_power"])
    if lacunas.empty:
        return lacunas
    alvo = pd.Timestamp(dia).date()
    inicio = pd.to_datetime(lacunas["inicio"])
    fim = pd.to_datetime(lacunas["fim"])
    return lacunas.loc[(inicio.dt.date <= alvo) & (fim.dt.date >= alvo)].reset_index(drop=True)


def consultar_falhas_referencia(df: pd.DataFrame) -> pd.DataFrame:
    """Consulta as falhas da data de referência especificada no plano W1."""
    return consultar_falhas_dia(df, "2007-04-28")


def analisar_mascara_falhas(df: pd.DataFrame) -> dict:
    """Compara a máscara de missing com calendário e valores vizinhos observados."""
    alvo = df["Global_active_power"].isna()
    hora = pd.Series(df.index.hour, index=df.index)
    semana = pd.Series(df.index.dayofweek, index=df.index)
    previo = df["Global_active_power"].shift(1)
    return {
        "missing_por_hora_pct": (alvo.groupby(hora).mean() * 100).to_dict(),
        "missing_por_dia_semana_pct": (alvo.groupby(semana).mean() * 100).to_dict(),
        "media_previa_missing": float(previo[alvo].mean()),
        "media_previa_observada": float(previo[~alvo].mean()),
    }

def classificar_lacunas(df_gaps: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Classifica lacunas, cobertura diária e exclusão de falhas das médias."""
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
    """Calcula os seis indicadores de cobertura e grava o JSON de auditoria."""
    colunas = df.columns
    missing_por_var = {c: float(df[c].isna().mean() * 100) for c in colunas}
    gaps = gap_runs(df["Global_active_power"])
    if gaps.empty:
        maior = {"inicio": None, "fim": None, "duracao_min": 0}
    else:
        linha = gaps.loc[gaps["duracao_min"].idxmax()]
        maior = {"inicio": str(linha.inicio), "fim": str(linha.fim),
                 "duracao_min": int(linha.duracao_min)}
    leituras = df.notna().any(axis=1)
    dias_sem = int((leituras.resample("D").sum() == 0).sum())
    mensal = (df["Global_active_power"].isna().resample("ME").mean() * 100).to_dict()
    res = {"n_linhas": len(df), "missing_total_pct": float(df.isna().to_numpy().mean() * 100),
           "missing_por_variavel_pct": missing_por_var, "maior_lacuna": maior,
           "dias_sem_leituras": dias_sem,
           "missing_por_mes": {str(k)[:7]: round(float(v), 2) for k, v in mensal.items()}}
    caminho = raiz_do_repo() / "results" / "janela_medidas.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res
