"""Testes dos contratos JSON usados pelo dashboard."""
import pytest
from lusoenergia.artifacts import validar_artefacto


@pytest.mark.parametrize("nome,dados", [
    ("p1_qualidade", {"missing_por_dia": [], "lacunas": [], "kpis": {
        "consumo_medio_diario": 1.0, "missing_pct": 0.5, "dias_sem_leituras": 1}}),
    ("p2_perfis", {"perfil_diario": [], "perfil_semanal": [], "pca": [],
        "variancia_explicada": []}),
    ("p3_previsao", {"mae_por_dobra": [], "variaveis": [],
        "delta_mae_submedicoes": [], "previsto_vs_real": [], "erro_por_periodo": []}),
    ("p4_fluxo", {"serie": [], "adwin": [], "grelha_alarmes": [], "n_alarmes": []}),
    ("ausencias", {"episodios": [], "recall_por_fracao": []}),
])
def test_validar_artefacto_aceita_contrato_minimo(nome, dados):
    """Aceita os cinco envelopes e as chaves autorizadas do dashboard."""
    validar_artefacto(nome, {"versao": 1, "config_hash": "a" * 64, "dados": dados})


def test_validar_artefacto_rejeita_previsto_vs_real_sem_baseline():
    """Exige real, previsto, baseline e data no detalhe P3."""
    dados = {"mae_por_dobra": [], "variaveis": [], "delta_mae_submedicoes": [],
             "previsto_vs_real": [{"data": "2007-01-01", "real": 1, "previsto": 1}],
             "erro_por_periodo": []}
    with pytest.raises(ValueError, match="previsto_vs_real"):
        validar_artefacto("p3_previsao", {"versao": 1, "config_hash": "a" * 64,
                                             "dados": dados})


def test_validar_artefacto_rejeita_kpi_textual():
    """Exige tipos numéricos nos KPIs novos de P1."""
    dados = {"missing_por_dia": [], "lacunas": [], "kpis": {
        "consumo_medio_diario": "1.0", "missing_pct": 0.5, "dias_sem_leituras": 1}}
    with pytest.raises(ValueError, match="numéricos"):
        validar_artefacto("p1_qualidade", {"versao": 1, "config_hash": "a" * 64,
                                             "dados": dados})
