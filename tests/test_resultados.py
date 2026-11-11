"""Testes do contrato de persistência dos resultados."""
import json
import numpy as np
from lusoenergia.resultados import (escrever_resultado, ler_resultado,
                                    escrever_grelha_alarmes)


def test_escrever_e_ler_resultados_sem_alterar_numeros(tmp_path):
    """Round-trip conserva valores e hash da configuração."""
    caminho = tmp_path / "results" / "resultados.json"
    dados = {"mae": np.float64(1.25), "contagem": np.int64(3)}
    escrever_resultado(dados, {"seed": 123}, caminho)
    resultado = ler_resultado(caminho)
    assert resultado["dados"] == {"mae": 1.25, "contagem": 3}
    assert len(resultado["config_hash"]) == 64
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
