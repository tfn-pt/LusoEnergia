"""Testes sintéticos para métricas da pergunta livre."""
import numpy as np
import pytest
from lusoenergia.ausencias import wilson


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
