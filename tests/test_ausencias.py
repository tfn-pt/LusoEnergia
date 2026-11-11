"""Testes sintéticos para métricas da pergunta livre."""
import numpy as np
import pytest
from lusoenergia.ausencias import wilson, referencia_normal, detetar_episodios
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


def test_detetar_usa_p95_da_razao_no_episodio():
    """Rejeita episódio cujo p95 de kWh/referência excede o limiar."""
    idx = pd.date_range("2007-02-01", periods=101, freq="D")
    diario = pd.DataFrame({"kwh": [10.0] * 101}, index=idx)
    diario.iloc[50:53, 0] = [2.0, 6.0, 7.0]
    cfg = {"ausencias": {"razao_media_max": 0.7, "p95_max": 0.6,
                         "n_min_dias": 3, "tolerancia_dias": 1}}
    assert detetar_episodios(diario, cfg).empty
