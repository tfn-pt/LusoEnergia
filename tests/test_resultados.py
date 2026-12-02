"""Testes do contrato de persistência dos resultados."""
import json
import numpy as np
from lusoenergia.resultados import (escrever_resultado, ler_resultado,
                                    escrever_grelha_alarmes)


def test_escrever_e_ler_resultados_sem_alterar_numeros(tmp_path):
    """Round-trip conserva valores e hash da configuração."""
    caminho = tmp_path / "results" / "resultados.json"
    dados = {"mae": np.float64(1.25), "contagem": np.int64(3)}
    escrever_resultado(dados, {"seed": 123, "janela": {"inicio": "a", "fim_exclusivo": "b"}}, caminho)
    resultado = ler_resultado(caminho)
    assert resultado["dados"] == {"mae": 1.25, "contagem": 3}
    assert len(resultado["config_hash"]) == 64
    assert resultado["contexto"]["seed"] == 123
    assert resultado["contexto"]["janela"]["inicio"] == "a"
    assert json.loads(caminho.read_text(encoding="utf-8")) == resultado


def test_escrever_grelha_regista_candidatos_e_hash(tmp_path):
    """Persiste linhas de grelha e parâmetros do ensaio para auditoria."""
    import pandas as pd
    caminho = tmp_path / "alarms_grid.json"
    grelha = pd.DataFrame([{"janela": 7, "limiar": 1.0, "ewma_alpha": 0.3,
                            "fa": 1.0, "recall": 0.8, "n_alarmes": 3,
                            "recall_por_fator": []}])
    escrever_grelha_alarmes(grelha, {"seed": 1}, {"janelas": [7]}, caminho)
    conteudo = json.loads(caminho.read_text(encoding="utf-8"))
    assert len(conteudo["config_hash"]) == 64
    assert conteudo["parametros"] == {"janelas": [7]}
    assert conteudo["grelha_alarmes"][0]["n_alarmes"] == 3


def test_tabela_relatorio_usa_ledger_e_marca_avaliacao_final_pendente():
    """Monta as cinco partes só com números do ledger e sem hipóteses congeladas."""
    from lusoenergia.relatorio import tabela_relatorio
    escolhida = {"janela": 7, "limiar": 1.25, "ewma_alpha": 0.5,
        "fa": 6.166667, "recall": 59/70, "selecionado": True,
        "recall_por_fator": [{"fator": 0.5, "k": 13, "n": 14},
            {"fator": 0.7, "k": 14, "n": 14}, {"fator": 1.3, "k": 11, "n": 14},
            {"fator": 1.5, "k": 7, "n": 14}, {"fator": 2., "k": 14, "n": 14}]}
    grelha = [{**escolhida, "selecionado": False} for _ in range(329)] + [escolhida]
    resultado = {"contexto": {"qualidade": {"ffill_max_min": 5}}, "dados": {
        "p1_qualidade": {"kpis": {"missing_pct": 0.5, "maior_lacuna_min": 360}},
        "p2_perfis": {"variancia_explicada": [0.5, 0.2]},
        "p3_previsao": {"mae_por_dobra": [
            {"modelo": "ridge_filter", "mae": 1.0}, {"modelo": "baseline_lag", "mae": 2.0}]},
        "p4_fluxo": {"grelha_alarmes": grelha}}}
    linhas = tabela_relatorio(resultado)
    assert len(linhas) == 5
    assert "330 combinações" in linhas[3]["mostram"]
    assert "70 injeções" in linhas[3]["nao_permite_concluir"]
    assert "6,17 falsos alarmes" in linhas[3]["recomendacao"]
    assert "avaliação final pendente de RUN_FINAL" in linhas[4]["mostram"]
    assert "H1" not in str(linhas[4])


def test_tabela_relatorio_simples_traduz_quatro_etapas():
    """Gera tabela acessível para apresentação com os mesmos números do ledger."""
    from lusoenergia.relatorio import tabela_relatorio_simples
    escolhida = {"janela": 7, "limiar": 1.25, "ewma_alpha": 0.5, "fa": 6.17, "recall": 0.84, "selecionado": True}
    resultado = {"contexto": {"qualidade": {"ffill_max_min": 5}}, "dados": {
        "p1_qualidade": {"kpis": {"missing_pct": 0.5, "maior_lacuna_min": 360}},
        "p2_perfis": {"variancia_explicada": [0.224, 0.154]},
        "p3_previsao": {"mae_por_dobra": [
            {"modelo": "ridge_filter", "mae": 6.0}, {"modelo": "baseline_lag", "mae": 6.6}]},
        "p4_fluxo": {"grelha_alarmes": [escolhida]}}}
    simples = tabela_relatorio_simples(resultado)
    assert len(simples) == 4
    assert all({"etapa", "o_que_encontramos", "como_foi_feito", "limite"}.issubset(r) for r in simples)
