"""Testes sintéticos para métricas da pergunta livre."""
import numpy as np
import pytest
import json
from lusoenergia.ausencias import (wilson, referencia_normal, detetar_episodios,
    gerar_ausencia, ensaiar_injecao, recall_por_fracao, escrever_ledger)
import pandas as pd


def test_wilson_intervalo_conhecido():
    """Devolve intervalo de Wilson válido para cinco sucessos em dez."""
    inferior, superior = wilson(5, 10)
    assert np.isclose(inferior, 0.2366, atol=1e-3)
    assert np.isclose(superior, 0.7634, atol=1e-3)


def test_wilson_sem_observacoes():
    """Indica NaN quando não há ensaios para estimar a proporção."""
    assert all(np.isnan(x) for x in wilson(0, 0))


def test_wilson_rejeita_contagens_impossiveis():
    """Rejeita sucessos fora do intervalo binomial."""
    with pytest.raises(ValueError):
        wilson(4, 3)


def test_referencia_normal_mediana_centrada_resiste_pico():
    """Dois passos de mediana centrada reduzem a influência de um pico."""
    idx = pd.date_range("2007-02-01", periods=101, freq="D")
    df = pd.DataFrame({"kwh": [10.0] * 101}, index=idx)
    df.loc[idx[50], "kwh"] = 1000.0
    ref = referencia_normal(df)
    assert ref.loc[idx[50], "ref_kwh"] == 10.0
    assert list(ref.columns) == ["ref_kwh"]


def test_detetar_episodios_com_limites_configurados():
    """Sinaliza três dias consecutivos com ambas as razões abaixo do limite."""
    idx = pd.date_range("2007-02-01", periods=101, freq="D")
    diario = pd.DataFrame({"kwh": [10.0] * 101}, index=idx)
    diario.iloc[50:53, diario.columns.get_loc("kwh")] = 5.0
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    episodios = detetar_episodios(diario, cfg)
    assert len(episodios) == 1
    assert episodios.iloc[0]["n_dias"] == 3
    assert episodios.iloc[0]["inicio"] == idx[50]
    assert np.isclose(episodios.iloc[0]["fracao_media_episodio"], 0.5)
    assert np.isclose(episodios.iloc[0]["fracao_p95_episodio"], 0.5)


def test_detetar_usa_p95_da_razao_no_episodio():
    """Rejeita episódio cujo p95 de kWh/referência excede o limiar."""
    idx = pd.date_range("2007-02-01", periods=101, freq="D")
    diario = pd.DataFrame({"kwh": [10.0] * 101}, index=idx)
    diario.iloc[50:53, 0] = [2.0, 6.0, 7.0]
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    assert detetar_episodios(diario, cfg).empty


def test_detetar_inclui_dia_tolerado_na_media_e_p95_do_episodio():
    """Inclui um dia ponteado no resumo quando baixa atividade recomeça."""
    idx = pd.date_range("2007-02-01", periods=101, freq="D")
    diario = pd.DataFrame({"kwh": [10.0] * 101}, index=idx)
    diario.loc[idx[[50, 51, 53, 54]], "kwh"] = [5.0, 5.0, 7.0, 5.0]
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    assert detetar_episodios(diario, cfg).empty


def test_gerar_ausencia_escolhe_dadores_normais_em_raio_de_trinta_dias():
    """Usa noite aleatória de outro dia normal e aplica o leak configurado."""
    idx = pd.date_range("2007-02-01", periods=121, freq="D")
    diario = pd.DataFrame({"kwh": 48.0, "noite_kwh": 9.0}, index=idx)
    diario.loc[idx[60:63], "noite_kwh"] = 6.0
    diario.loc[idx[30:33], "kwh"] = 5.0
    original = diario.copy()
    rng = np.random.default_rng([107742, 51])
    saida = gerar_ausencia(diario, idx[60], 3, 60, rng)
    assert np.allclose(saida.loc[idx[60:63], "kwh"], 37.0)
    pd.testing.assert_frame_equal(diario, original)
    assert all(dador not in idx[60:63] and abs((dador - idx[60]).days) <= 30
               for dador in saida.attrs["dias_doadores"])
    assert all(dador not in idx[30:33] for dador in saida.attrs["dias_doadores"])


def test_recall_por_fracao_resume_sucessos_e_wilson():
    """Agrupa ensaios por fração do normal e calcula o intervalo de Wilson."""
    ensaios = pd.DataFrame({"fracao_normal": [0.5, 0.5, 0.7],
                            "detetada": [True, False, True]})
    resultado = recall_por_fracao(ensaios)
    assert resultado[0]["k"] == 1 and resultado[0]["n"] == 2
    assert resultado[1]["recall"] == 1.0


def test_ensaiar_injecao_compara_deteccao_com_intervalo_conhecido():
    """Conta deteção quando o episódio cobre pelo menos metade da injeção."""
    idx = pd.date_range("2007-02-01", periods=41, freq="D")
    diario = pd.DataFrame({"kwh": 48.0, "noite_kwh": 6.0}, index=idx)
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    caso = ensaiar_injecao(diario, cfg, idx[19], 3, 0,
                           np.random.default_rng([107742, 52]))
    assert caso["detetada"] is True
    assert np.isclose(caso["fracao_normal"], 0.5)


def test_escrever_ledger_guarda_hash_configuracao(tmp_path):
    """Grava recall e hash estável da configuração em JSON."""
    ensaios = pd.DataFrame({"fracao_normal": [0.5], "detetada": [True]})
    caminho = tmp_path / "ledger.json"
    ledger = escrever_ledger(caminho, {"seed": 107742}, ensaios)
    gravado = json.loads(caminho.read_text(encoding="utf-8"))
    assert len(ledger["config_hash"]) == 64
    assert gravado == ledger


def test_ensaiar_falha_medicao_nao_sinaliza_falha_como_ausencia():
    """Injetar NaN como falha de medição não deve ser classificado como ausência."""
    from lusoenergia.ausencias import ensaiar_falha_medicao
    idx = pd.date_range("2007-02-01", periods=40, freq="D")
    diario = pd.DataFrame({"kwh": 25.0, "noite_kwh": 3.0, "cobertura": 1.0}, index=idx)
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    res = ensaiar_falha_medicao(diario, cfg, idx[15], 4)
    assert res["classificada_como_ausencia"] is False
    assert res["duracao_dias"] == 4
