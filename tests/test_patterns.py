"""Testes do diagnóstico exploratório com drill-down horário."""
import pandas as pd
from lusoenergia.patterns import diagnosticar_pico_diario


def test_diagnosticar_pico_compara_mesmo_dia_semana_e_detalha_horas():
    """Localiza consumo máximo e devolve horário, submedidas e amostra semanal."""
    idx = pd.date_range("2007-02-05", periods=14 * 1440, freq="min")
    potencia = [0.06] * len(idx)
    potencia[7 * 1440:8 * 1440] = [0.12] * 1440
    df = pd.DataFrame({"Global_active_power": potencia, "Sub_metering_1": 60,
                       "Sub_metering_2": 120, "Sub_metering_3": 180}, index=idx)
    cfg = {"qualidade": {"cobertura_diaria_min": 0.8, "falha_medicao_min": 360}}
    resultado = diagnosticar_pico_diario(df, cfg)
    assert resultado["resumo"]["data"] == idx[7 * 1440].normalize()
    assert resultado["resumo"]["n_mesmo_dia_semana"] == 2
    assert len(resultado["horas"]) == 24
    assert resultado["submedidas"]["sub_metering_3_kwh"] == 259.2
