"""Testes sintéticos dos resíduos temporais e alarmes ADWIN."""
import numpy as np
import pandas as pd
from lusoenergia.drift import sinais_abc, correr_adwin


def test_sinais_abc_separam_perfil_semanal_e_lag_sete_dias():
    """Calcula B contra o perfil semanal e C contra a semana anterior."""
    idx = pd.date_range("2007-02-01", periods=28, freq="D")
    valores = pd.Series(np.tile([1., 2., 3., 4., 5., 6., 7.], 4), index=idx)
    valores.iloc[21:] += 10
    sinais = sinais_abc(valores)
    assert sinais.loc[idx[20], "C"] == 0
    assert sinais.loc[idx[21], "C"] == 10
    assert sinais.loc[idx[21], "A"] == 11


def test_correr_adwin_sinaliza_mudanca_sintetica():
    """Emite alarme River numa série sintética com alteração sustentada."""
    idx = pd.date_range("2007-02-01", periods=300, freq="D")
    serie = pd.Series([0.0] * 150 + [10.0] * 150, index=idx)
    alarmes = correr_adwin(serie, "A")
    assert not alarmes.empty
    assert (alarmes["sinal"] == "A").all()
    assert alarmes["t"].min() >= idx[150]
