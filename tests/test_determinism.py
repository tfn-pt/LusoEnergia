"""Testes da verificação de determinismo das etapas aleatórias."""
import numpy as np
import pandas as pd
from lusoenergia.determinism import verificar_determinismo


def test_verificar_determinismo_confirma_igualdade_com_mesma_seed():
    """Confirma que drift e ausências repetem resultados idênticos com a mesma seed."""
    idx = pd.date_range("2007-02-01", periods=120, freq="D")
    rng = np.random.default_rng([107742, 999])
    diario = pd.DataFrame({
        "kwh": 25.0 + rng.normal(0, 2.0, len(idx)),
        "noite_kwh": 3.0,
        "cobertura": 1.0,
    }, index=idx)
    cfg = {
        "seed": 107742,
        "qualidade": {"cobertura_diaria_min": 0.8},
        "drift": {"n_anomalias": 10, "fatores": [0.5, 0.7, 1.3, 1.5, 2.0]},
        "ausencias": {
            "razao_media_max": 0.7, "p95_max": 0.6, "n_min_dias": 3,
            "tolerancia_dias": 1, "divisao": {"afinacao_fim": "2007-05-01"},
        },
    }
    res = verificar_determinismo(diario, cfg)
    assert res["ok"] is True
    assert res["drift_ok"] is True and res["ausencias_ok"] is True
