"""Testes de causalidade temporal das variáveis de previsão."""
import numpy as np
import pandas as pd
from lusoenergia.features import FEATURES, build_features, carregar_calendario
from lusoenergia.config import carregar_config


def test_build_features_usa_16_features_com_calendario_verificado():
    """Cria as 16 variáveis enumeradas no apêndice quando há férias verificadas."""
    idx = pd.date_range("2007-02-01", periods=20, freq="D")
    diario = pd.DataFrame({"kwh": np.arange(20, dtype=float), "cozinha_kwh": 1.0,
                           "lavandaria_kwh": 2.0, "aquecimento_kwh": 3.0,
                           "noite_kwh": 0.2, "tensao_media": 230.0}, index=idx)
    ferias = pd.DataFrame([{"inicio": "2007-02-05", "fim": "2007-02-08",
                            "verificado_em": "2026-11-11"}])
    features = build_features(diario, {idx[0].date()}, ferias)
    assert len(FEATURES) == 16
    assert len(features.columns) == 16
    assert features.loc[idx[5], "ferias_zonaC"] == 1
    assert features.loc[idx[0], "feriado_fr"] == 1


def test_build_features_omite_ferias_sem_dados_verificados():
    """Omite a variável escolar se o calendário não estiver verificado."""
    idx = pd.date_range("2007-02-01", periods=10, freq="D")
    diario = pd.DataFrame({nome: 1.0 for nome in ["kwh", "cozinha_kwh",
        "lavandaria_kwh", "aquecimento_kwh", "noite_kwh", "tensao_media"]}, index=idx)
    ferias = pd.DataFrame([{"inicio": "2007-02-02", "fim": "2007-02-04",
                            "verificado_em": "não verificado"}])
    assert "ferias_zonaC" not in build_features(diario, set(), ferias)


def test_carregar_calendario_retorna_feriados_e_ferias_verificadas():
    """Lê feriados e períodos escolares verificados do projeto."""
    feriados, ferias = carregar_calendario(carregar_config())
    assert pd.Timestamp("2007-12-25").date() in feriados
    assert len(ferias) > 0
    assert not ferias["verificado_em"].eq("não verificado").any()


def test_no_leakage_alterar_dia_e_futuro_nao_muda_passado():
    """Multiplicar o consumo desde d não altera as variáveis anteriores a d."""
    idx = pd.date_range("2007-02-01", periods=40, freq="D")
    diario = pd.DataFrame({nome: np.arange(40, dtype=float) + 1 for nome in
        ["kwh", "cozinha_kwh", "lavandaria_kwh", "aquecimento_kwh", "noite_kwh", "tensao_media"]}, index=idx)
    ferias = pd.DataFrame([{"inicio": "2007-02-02", "fim": "2007-02-04",
                            "verificado_em": "2026-11-11"}])
    original = build_features(diario, set(), ferias)
    alterado = diario.copy()
    alterado.loc[idx[25]:, :] *= 10
    comparado = build_features(alterado, set(), ferias)
    pd.testing.assert_frame_equal(original.iloc[:25], comparado.iloc[:25])
