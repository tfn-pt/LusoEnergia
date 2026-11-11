"""Testes de agregação sintética de consumo."""
import numpy as np
import pandas as pd
from lusoenergia.agg import energia


def test_energia_dia_de_60_watts():
    """Converte 1440 leituras de 60 W em 1,44 kWh com cobertura total."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(1440, 0.06)}, index=idx)
    diario = energia(df, "D")
    assert diario.iloc[0]["kwh"] == 1.44
    assert diario.iloc[0]["cobertura"] == 1.0
