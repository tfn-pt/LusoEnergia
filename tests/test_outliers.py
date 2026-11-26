"""Testes de sinalização sem remoção de valores."""
import pandas as pd
from lusoenergia.outliers import (iqr_flags, z_robusto, pivot_dia_hora,
                                  tabela_outliers, resumo_descritivo)


def test_iqr_flags_sinaliza_sem_alterar_serie():
    """Marca o extremo superior e preserva a série de entrada."""
    serie = pd.Series([1, 2, 2, 3, 4, 100], dtype="float64")
    sinalizados = iqr_flags(serie)
    assert sinalizados.tolist() == [False, False, False, False, False, True]
    assert serie.iloc[-1] == 100


def test_z_robusto_usa_mediana_e_mad():
    """Centra pela mediana e escala pelo MAD."""
    serie = pd.Series([1.0, 2.0, 3.0, 100.0])
    z = z_robusto(serie)
    assert z.iloc[1] < 0.0
    assert z.iloc[2] > 0.0
    assert z.iloc[3] > z.iloc[2]


def test_z_robusto_mad_zero_sinaliza_desvio():
    """Trata MAD zero sem dividir por zero e destaca o valor isolado."""
    z = z_robusto(pd.Series([1.0, 1.0, 1.0, 5.0]))
    assert (z.iloc[:3] == 0).all()
    assert z.iloc[3] == float("inf")


def test_pivot_dia_hora_preserva_dias_e_horas():
    """Organiza leituras em linhas por dia e colunas por hora."""
    idx = pd.date_range("2007-02-01", periods=48, freq="h")
    df = pd.DataFrame({"Global_active_power": range(48)}, index=idx)
    pivot = pivot_dia_hora(df)
    assert pivot.shape == (2, 24)
    assert pivot.iloc[1, 0] == 24


def test_tabela_outliers_mantem_valor_e_hipotese():
    """Devolve data, valor e motivo de investigação sem filtrar a origem."""
    idx = pd.date_range("2007-02-01", periods=6, freq="D")
    serie = pd.Series([1, 2, 2, 3, 4, 100], index=idx, dtype="float64")
    tabela = tabela_outliers(serie)
    assert list(tabela.columns) == ["data", "valor", "hipotese"]
    assert tabela.iloc[0]["valor"] == 100


def test_resumo_descritivo_devolve_quantiles():
    """Inclui mediana e percentil 95 no resumo."""
    res = resumo_descritivo(pd.Series([1.0, 2.0, 3.0, 4.0]))
    assert res["50%"] == 2.5
    assert "95%" in res.index


def test_diagnosticar_outliers_enriquece_sem_eliminar():
    """Atribui hipóteses contextuais aos dias extremos sem alterar a série."""
    from lusoenergia.outliers import diagnosticar_outliers
    idx = pd.date_range("2007-02-01", periods=6, freq="D")
    diario = pd.DataFrame({"kwh": [20.0, 21.0, 90.0, 20.5, 22.0, 19.5],
                           "noite_kwh": [2.0, 2.0, 15.0, 2.0, 2.0, 2.0],
                           "aquecimento_kwh": [5.0, 5.0, 30.0, 5.0, 5.0, 5.0]}, index=idx)
    res = diagnosticar_outliers(diario, set(), pd.DataFrame())
    assert len(res) == 1
    assert res.iloc[0]["dia_semana"] == "sábado"
    assert "não eliminar" in res.iloc[0]["hipotese"]
    assert "causa" not in res.iloc[0]["hipotese"].lower()
