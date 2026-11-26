"""Testes dos contratos JSON usados pelo dashboard."""
import pytest
from lusoenergia.artifacts import (validar_artefacto, _jsonavel, _hash_config,
                                   _envelope, _datas_ferias, _ler_grelha,
                                   _dados_p1, _dados_p2, _dados_p3, _dados_p4,
                                   _dados_ausencias, _escrever_artefactos)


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


def test_jsonavel_hash_e_envelope_sao_estaveis():
    """Serializa datas/NumPy e valida envelope de forma determinista."""
    import numpy as np
    import pandas as pd
    valor = _jsonavel({"data": pd.Timestamp("2007-02-01"), "n": np.int64(2),
                       "vazio": float("nan"), "infinito": float("inf")})
    assert valor == {"data": "2007-02-01T00:00:00", "n": 2,
                     "vazio": None, "infinito": None}
    cfg = {"seed": 107742}
    assert _hash_config(cfg) == _hash_config(cfg)
    assert _envelope("p1_qualidade", {"missing_por_dia": [], "lacunas": [],
        "kpis": {"consumo_medio_diario": 0, "missing_pct": 0,
                 "dias_sem_leituras": 0}}, _hash_config(cfg))["versao"] == 1


def test_datas_ferias_expande_fim_exclusivo():
    """Expande intervalo de férias com fim exclusivo, sem incluir o último dia."""
    import pandas as pd
    ferias = pd.DataFrame([{"inicio": "2007-04-01", "fim": "2007-04-04"}])
    assert list(_datas_ferias(ferias)) == list(pd.date_range("2007-04-01", periods=3))


def test_ler_grelha_falha_com_mensagem_se_ainda_nao_existir(tmp_path):
    """Não produz artefacto P4 se a grelha medida ainda não existir."""
    with pytest.raises(FileNotFoundError, match="ainda não foi gerado"):
        _ler_grelha(tmp_path / "alarms_grid.json")


def test_dados_p1_e_p2_cumprem_contratos_com_dados_sinteticos():
    """Monta qualidade e perfis a partir de uma semana completa conhecida."""
    import numpy as np
    import pandas as pd
    from lusoenergia.agg import diario
    idx = pd.date_range("2007-02-01", periods=7 * 1440, freq="min")
    df = pd.DataFrame({"Global_active_power": 0.06 + np.sin(np.arange(len(idx)) / 80) ** 2,
        "Global_reactive_power": 0.1, "Voltage": 230.0, "Global_intensity": 2.0,
        "Sub_metering_1": 1.0, "Sub_metering_2": 2.0, "Sub_metering_3": 3.0}, index=idx)
    cfg = {"qualidade": {"cobertura_diaria_min": 0.8, "falha_medicao_min": 360,
                         "ffill_max_min": 5}}
    dias = diario(df, 0.8, 360)
    p1 = _dados_p1(df, dias, cfg)
    p2 = _dados_p2(df, cfg)
    assert {"missing_por_dia", "missing_por_mes", "lacunas", "kpis"}.issubset(p1)
    assert {"perfil_diario", "perfil_semanal", "perfil_horario_tipo_dia", "submedicoes",
            "resumo_mensal", "outliers_investigados", "pca", "variancia_explicada",
            "resumo_fim_semana"}.issubset(p2)
    assert {"conclusao", "diferenca_pct"}.issubset(p2["resumo_fim_semana"])
    assert len(p2["perfil_diario"]) == 24 and len(p2["pca"]) == 7
    assert {"data", "variavel", "pct"}.issubset(p1["missing_por_dia"][0])


def test_dados_p1_e_p2_incluem_calendario_estacoes_e_leitura_pca():
    """Campos aditivos: calendário diário, faixas de estação e leitura de PC1/PC2."""
    import numpy as np
    import pandas as pd
    from lusoenergia.agg import diario
    idx = pd.date_range("2007-02-26", periods=7 * 1440, freq="min")
    df = pd.DataFrame({"Global_active_power": 0.06 + np.sin(np.arange(len(idx)) / 80) ** 2,
        "Global_reactive_power": 0.1, "Voltage": 230.0, "Global_intensity": 2.0,
        "Sub_metering_1": 1.0, "Sub_metering_2": 2.0, "Sub_metering_3": 3.0}, index=idx)
    df.iloc[1440:1450] = np.nan
    cfg = {"qualidade": {"cobertura_diaria_min": 0.8, "falha_medicao_min": 360, "ffill_max_min": 5}}
    p1 = _dados_p1(df, diario(df, 0.8, 360), cfg)
    p2 = _dados_p2(df, cfg)
    assert len(p1["missing_calendario"]) == 7 and p1["missing_calendario"][1]["min_em_falta"] == 10
    assert p1["missing_calendario"][1]["classe"] == 2 and p1["variaveis_falham_juntas"] is True
    assert len(p1["missing_por_variavel"]) == 7
    linha = next(r for r in p1["missing_por_dia"]
                 if r["variavel"] == "Voltage" and str(r["data"]).startswith("2007-02-27"))
    assert linha["min_em_falta"] == 10 and linha["classe"] == 2
    assert [f["estacao"] for f in p1["contexto_temporal"]["faixas_estacoes"]] == ["inverno", "primavera"]
    assert [l["pc"] for l in p2["pca_leitura"]] == ["PC1", "PC2"]
    assert {"estacao", "grupo"}.issubset(p2["pca"][0]) and "tsne_nota" in p2
    assert p2["pca_eixos"]["x"].startswith("PC1") and p2["pca_eixos"]["y"].startswith("PC2")


def test_dados_p4_serializa_serie_adwin_e_grelha_sintetica():
    """Monta a página de fluxo com uma grelha e uma série curtas conhecidas."""
    import numpy as np
    import pandas as pd
    from lusoenergia.agg import diario
    idx = pd.date_range("2007-02-01", periods=28 * 1440, freq="min")
    valores = 0.08 + np.sin(np.arange(len(idx)) / 100) ** 2
    df = pd.DataFrame({"Global_active_power": valores}, index=idx)
    dias = diario(df, 0.8, 360)
    from lusoenergia.config import carregar_config
    cfg = carregar_config()
    cfg["stream"].update({"ewma_alpha": 0.3, "janela_dias": 7})
    grelha = [{"janela": 7, "limiar": 2.0, "ewma_alpha": 0.3,
               "fa": 0.0, "recall": 1.0, "n_alarmes": 2,
               "recall_por_fator": []}]
    dados = _dados_p4(df, dias, cfg, grelha)
    assert len(dados["serie"]) == 28 * 2 + 21
    assert {r["sinal"] for r in dados["serie"]} == {"A", "B", "C"}
    assert len(dados["grelha_alarmes"]) == len(dados["n_alarmes"]) == 1
    assert dados["grelha_alarmes"][0]["selecionado"] is True
    assert "sensibilidades" in dados and all("frase" in r and "alarmes" in r for r in dados["sensibilidades"])


def test_dados_p3_produz_previsoes_oos_metricas_e_variaveis():
    """Produz previsões fora da amostra e métricas com diário sintético."""
    import numpy as np
    import pandas as pd
    from lusoenergia.config import carregar_config
    from lusoenergia.artifacts import _dados_p3
    cfg = carregar_config()
    idx = pd.date_range(cfg["janela"]["inicio"], periods=120, freq="D")
    rng = np.random.default_rng([cfg["seed"], 99])
    consumo = 10 + rng.normal(0, 0.4, len(idx))
    diario = pd.DataFrame({"kwh": consumo, "cobertura": 1.0,
        "cozinha_kwh": consumo * 0.1, "lavandaria_kwh": consumo * 0.2,
        "aquecimento_kwh": consumo * 0.3, "noite_kwh": consumo * 0.25,
        "tensao_media": 230.0}, index=idx)
    dados = _dados_p3(diario, cfg)
    assert len(dados["previsto_vs_real"]) > 0
    assert len(dados["mae_por_dobra"]) == 30
    assert {"dobra", "modelo"}.issubset(dados["previsto_vs_real"][0])
    assert {"ridge_filter", "ridge_rfe", "ridge_lasso", "baseline_lag"} == {
        r["modelo"] for r in dados["previsto_vs_real"]}
    assert {"nome", "freq_dobras", "metodos"}.issubset(dados["variaveis"][0])
    assert {"periodo", "modelo", "mae", "rmse", "mase"}.issubset(dados["erro_por_periodo"][0])


def test_dados_ausencias_nao_inventa_recall_final():
    """Serializa episódios observados e mantém recall final vazio sem RUN_FINAL."""
    import pandas as pd
    from lusoenergia.config import carregar_config
    from lusoenergia.artifacts import _dados_ausencias
    cfg = carregar_config()
    idx = pd.date_range(cfg["janela"]["inicio"], periods=10, freq="D")
    diario = pd.DataFrame({"kwh": 10.0, "noite_kwh": 2.0, "cobertura": 1.0}, index=idx)
    dados = _dados_ausencias(diario, cfg)
    assert dados["episodios"] == [] and dados["recall_por_fracao"] == []


def test_escrever_artefactos_valida_e_grava_os_cinco_json(tmp_path):
    """Grava os contratos numa pasta temporária e limita os ficheiros a 2 MB."""
    dados = {
        "p1_qualidade": {"missing_por_dia": [], "lacunas": [], "kpis": {
            "consumo_medio_diario": 1, "missing_pct": 0, "dias_sem_leituras": 0}},
        "p2_perfis": {"perfil_diario": [], "perfil_semanal": [], "pca": [], "variancia_explicada": []},
        "p3_previsao": {"mae_por_dobra": [], "variaveis": [], "delta_mae_submedicoes": [],
                        "previsto_vs_real": [], "erro_por_periodo": []},
        "p4_fluxo": {"serie": [], "adwin": [], "grelha_alarmes": [], "n_alarmes": []},
        "ausencias": {"episodios": [], "recall_por_fracao": []}}
    paths = _escrever_artefactos(dados, tmp_path, "a" * 64)
    assert len(paths) == 5 and all(path.stat().st_size < 2_000_000 for path in paths)
