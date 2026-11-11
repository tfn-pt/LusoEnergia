"""Contratos e geração dos JSON pré-calculados do dashboard."""
import re
from numbers import Real

CONTRATOS = {
    "p1_qualidade": {"missing_por_dia", "lacunas", "kpis"},
    "p2_perfis": {"perfil_diario", "perfil_semanal", "pca", "variancia_explicada"},
    "p3_previsao": {"mae_por_dobra", "variaveis", "delta_mae_submedicoes",
                    "previsto_vs_real", "erro_por_periodo"},
    "p4_fluxo": {"serie", "adwin", "grelha_alarmes", "n_alarmes"},
    "ausencias": {"episodios", "recall_por_fracao"},
}


def validar_artefacto(nome: str, artefacto: dict) -> None:
    """Valida envelope, chaves e tipos básicos de um artefacto A.8."""
    nome = nome.removesuffix(".json")
    if nome not in CONTRATOS:
        raise ValueError(f"Artefacto desconhecido: {nome}.")
    if type(artefacto.get("versao")) is not int or artefacto["versao"] != 1:
        raise ValueError("versao tem de ser o inteiro 1.")
    if not re.fullmatch(r"[0-9a-f]{64}", artefacto.get("config_hash", "")):
        raise ValueError("config_hash tem de ser SHA-256 hexadecimal.")
    dados = artefacto.get("dados")
    if not isinstance(dados, dict) or not CONTRATOS[nome].issubset(dados):
        raise ValueError(f"dados não cumprem o contrato de {nome}.")
    if any(not isinstance(dados[chave], list) for chave in CONTRATOS[nome]
           if chave != "kpis"):
        raise ValueError("Campos de registos devem ser listas.")
    if nome == "p1_qualidade":
        _validar_kpis(dados["kpis"])
    if nome == "p3_previsao":
        _validar_previsoes(dados)
    if nome == "p4_fluxo":
        _validar_contagens(dados["n_alarmes"])


def _validar_kpis(kpis):
    """Valida nomes e tipos dos indicadores novos da página 1."""
    chaves = ("consumo_medio_diario", "missing_pct", "dias_sem_leituras")
    if not set(chaves).issubset(kpis):
        raise ValueError("kpis de P1 incompletos.")
    if not all(isinstance(kpis[k], Real) for k in chaves):
        raise ValueError("kpis de P1 têm de ser numéricos.")


def _validar_previsoes(dados):
    """Valida campos previstos/observados e erros agregados por período."""
    for linha in dados["previsto_vs_real"]:
        if not {"data", "real", "previsto", "baseline"}.issubset(linha):
            raise ValueError("previsto_vs_real deve ter data, real, previsto e baseline.")
    for linha in dados["erro_por_periodo"]:
        if not {"periodo", "modelo", "mae", "rmse", "mase"}.issubset(linha):
            raise ValueError("erro_por_periodo incompleto.")


def _validar_contagens(linhas):
    """Valida contagens de alarmes para cada janela e limiar."""
    for linha in linhas:
        if not {"janela", "limiar", "n"}.issubset(linha):
            raise ValueError("n_alarmes deve identificar janela, limiar e contagem.")
        if not all(isinstance(linha[k], Real) for k in ("janela", "limiar", "n")):
            raise ValueError("janela, limiar e n têm de ser numéricos.")
