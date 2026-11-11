"""Testes sintéticos para métricas da pergunta livre."""
import numpy as np
import pytest
from lusoenergia.ausencias import wilson, referencia_normal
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
    df = pd.DataFrame({"kwh": [10.0] * 101, "p95_kwh": [2.0] * 101}, index=idx)
    df.loc[idx[50], "kwh"] = 1000.0
    ref = referencia_normal(df)
    assert ref.loc[idx[50], "ref_kwh"] == 10.0
    assert ref.loc[idx[50], "ref_p95_kwh"] == 2.0
