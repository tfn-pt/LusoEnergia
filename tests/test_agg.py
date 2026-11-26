"""Testes de agregação sintética de consumo."""
import numpy as np
import pandas as pd
from lusoenergia.agg import (energia, diario, perfil_diario, perfil_semanal,
                             sumario_hora_dia_semana)


def test_energia_dia_de_60_watts():
    """Converte 1440 leituras de 60 W em 1,44 kWh com cobertura total."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(1440, 0.06)}, index=idx)
    diario = energia(df, "D")
    assert diario.iloc[0]["kwh"] == 1.44
    assert diario.iloc[0]["cobertura"] == 1.0


def test_diario_mascara_dia_com_70_por_cento_de_cobertura():
    """Devolve energia NaN quando só 70% das leituras são válidas."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    valores = np.full(1440, 0.06)
    valores[:432] = np.nan
    resultado = diario(pd.DataFrame({"Global_active_power": valores}, index=idx), 0.8)
    assert resultado.iloc[0]["cobertura"] == 0.7
    assert pd.isna(resultado.iloc[0]["kwh"])


def test_diario_exclui_dias_intersectados_por_falha_longa():
    """Uma falha longa que cruza a meia-noite exclui ambos os dias da média."""
    idx = pd.date_range("2007-02-01", periods=2 * 1440, freq="min")
    valores = np.full(len(idx), 0.06)
    valores[20 * 60 + 30:27 * 60 + 30] = np.nan
    df = pd.DataFrame({"Global_active_power": valores}, index=idx)
    resultado = diario(df, min_cobertura=0.8, falha_medicao_min=360)
    assert (resultado["cobertura"] > 0.8).all()
    assert resultado["kwh"].isna().all()


def test_perfil_diario_mantem_24_horas():
    """Calcula uma média por hora com cobertura completa."""
    idx = pd.date_range("2007-02-01", periods=2880, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(2880, 0.06)}, index=idx)
    perfil = perfil_diario(df)
    assert len(perfil) == 24
    assert np.allclose(perfil["kwh"], 0.06)
    assert np.allclose(perfil["cobertura"], 1.0)


def test_perfil_semanal_tem_sete_dias():
    """Resume uma semana sintética em sete médias diárias."""
    idx = pd.date_range("2007-02-05", periods=7 * 1440, freq="min")
    df = pd.DataFrame({"Global_active_power": np.full(len(idx), 0.06)}, index=idx)
    perfil = perfil_semanal(df, min_cobertura=0.8)
    assert len(perfil) == 7
    assert np.allclose(perfil["kwh"], 1.44)


def test_diario_agrega_submedidas_noite_e_tensao():
    """Produz colunas diárias do contrato com unidades indicadas."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"Global_active_power": 0.06, "Sub_metering_1": 60,
                       "Sub_metering_2": 120, "Sub_metering_3": 180,
                       "Voltage": 230.0}, index=idx)
    resultado = diario(df)
    assert np.isclose(resultado.loc[idx[0].normalize(), "cozinha_kwh"], 86.4)
    assert np.isclose(resultado.loc[idx[0].normalize(), "lavandaria_kwh"], 172.8)
    assert np.isclose(resultado.loc[idx[0].normalize(), "aquecimento_kwh"], 259.2)
    assert np.isclose(resultado.loc[idx[0].normalize(), "noite_kwh"], 0.36)
    assert resultado.loc[idx[0].normalize(), "tensao_media"] == 230.0


def test_sumario_hora_dia_semana_inclui_n():
    """Conta horas observadas por combinação de hora e dia da semana."""
    idx = pd.date_range("2007-02-05", periods=14 * 1440, freq="min")
    df = pd.DataFrame({"Global_active_power": 0.06}, index=idx)
    resumo = sumario_hora_dia_semana(df)
    assert len(resumo) == 24 * 7
    assert resumo["n"].eq(2).all()
    assert np.allclose(resumo["kwh"], 0.06)
