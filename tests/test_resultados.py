"""Testes do contrato de persistência dos resultados."""
import json
import numpy as np
from lusoenergia.resultados import escrever_resultado, ler_resultado


def test_escrever_e_ler_resultados_sem_alterar_numeros(tmp_path):
    """Round-trip conserva valores e hash da configuração."""
    caminho = tmp_path / "results" / "resultados.json"
    dados = {"mae": np.float64(1.25), "contagem": np.int64(3)}
    escrever_resultado(dados, {"seed": 123}, caminho)
    resultado = ler_resultado(caminho)
    assert resultado["dados"] == {"mae": 1.25, "contagem": 3}
    assert len(resultado["config_hash"]) == 64
    assert json.loads(caminho.read_text(encoding="utf-8")) == resultado
