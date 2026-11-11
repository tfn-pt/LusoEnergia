"""Construção de variáveis de previsão sem fuga temporal."""
import numpy as np
import pandas as pd
from holidays import France

FEATURES = [
    ("lag1", "kwh.shift(1)", "consumo de ontem já observado"),
    ("lag2", "kwh.shift(2)", "consumo de há dois dias já observado"),
    ("lag7", "kwh.shift(7)", "consumo do mesmo dia da semana anterior"),
    ("media7", "rolling(7).mean().shift(1)", "sete dias anteriores já observados"),
    ("desvio7", "rolling(7).std().shift(1)", "sete dias anteriores já observados"),
    ("dia_semana", "índice do calendário", "conhecido antes do dia d"),
    ("fim_semana", "dia_semana >= 5", "conhecido antes do dia d"),
    ("feriado_fr", "calendário francês", "conhecido antes do dia d"),
    ("ferias_zonaC", "calendário escolar Zona C", "conhecido antes do dia d"),
    ("mes_sin", "sin(2π*mês/12)", "conhecido antes do dia d"),
    ("mes_cos", "cos(2π*mês/12)", "conhecido antes do dia d"),
    ("cozinha_lag1", "cozinha_kwh.shift(1)", "submedida de ontem já observada"),
    ("lavandaria_lag1", "lavandaria_kwh.shift(1)", "submedida de ontem já observada"),
    ("aquecimento_lag1", "aquecimento_kwh.shift(1)", "submedida de ontem já observada"),
    ("noite_lag1", "noite_kwh.shift(1)", "noite de ontem já observada"),
    ("tensao_media_lag1", "tensao_media.shift(1)", "tensão média de ontem já observada"),
]


def carregar_calendario(cfg: dict) -> tuple[set, pd.DataFrame]:
    """Carrega feriados franceses e férias escolares verificadas."""
    from lusoenergia.config import raiz_do_repo
    raiz = raiz_do_repo()
    inicio = pd.Timestamp(cfg["janela"]["inicio"])
    fim = pd.Timestamp(cfg["janela"]["fim_exclusivo"])
    feriados = set(France(years=range(inicio.year, fim.year + 1)).keys())
    caminho = raiz / "data/external/ferias_zonaC.csv"
    ferias = pd.read_csv(caminho) if caminho.exists() else pd.DataFrame()
    if not ferias.empty and ("verificado_em" not in ferias or ferias["verificado_em"].eq("não verificado").any()):
        ferias = pd.DataFrame()
    return feriados, ferias


def build_features(diario: pd.DataFrame, feriados: set,
                   ferias: pd.DataFrame) -> pd.DataFrame:
    """Cria preditores de d apenas com histórico anterior ou calendário."""
    idx = diario.index
    saida = pd.DataFrame(index=idx)
    for n in (1, 2, 7):
        saida[f"lag{n}"] = diario["kwh"].shift(n)
    saida["media7"] = diario["kwh"].rolling(7).mean().shift(1)
    saida["desvio7"] = diario["kwh"].rolling(7).std().shift(1)
    saida["dia_semana"] = idx.dayofweek
    saida["fim_semana"] = (idx.dayofweek >= 5).astype(int)
    saida["feriado_fr"] = [int(d.date() in feriados) for d in idx]
    mes = idx.month - 1
    saida["mes_sin"] = np.sin(2 * np.pi * mes / 12)
    saida["mes_cos"] = np.cos(2 * np.pi * mes / 12)
    for nome in ("cozinha", "lavandaria", "aquecimento", "noite", "tensao_media"):
        saida[f"{nome}_lag1"] = diario[f"{nome}_kwh" if nome != "tensao_media" else nome].shift(1)
    if not ferias.empty and "verificado_em" in ferias and not ferias["verificado_em"].eq("não verificado").any():
        dias_ferias = set()
        for linha in ferias.itertuples(index=False):
            dias_ferias.update(pd.date_range(linha.inicio, pd.Timestamp(linha.fim) - pd.Timedelta(days=1), freq="D"))
        saida["ferias_zonaC"] = idx.isin(dias_ferias).astype(int)
    return saida
