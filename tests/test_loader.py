"""Testes unitários do carregador e validação de contratos."""
import pandas as pd
import pytest
from lusoenergia.io import validar_dados
from lusoenergia.config import raiz_do_repo
from pathlib import Path


def test_raiz_do_repo_independente_do_directorio_actual(tmp_path, monkeypatch):
    """Resolve a raiz do pacote quando o processo estÃ¡ noutra pasta."""
    monkeypatch.chdir(tmp_path)
    assert raiz_do_repo() == Path(__file__).resolve().parents[1]


def test_validar_dados_sucesso():
    idx = pd.date_range("2007-02-01 00:00:00", periods=5, freq="min")
    df = pd.DataFrame({
        "Global_active_power": [1.0, 2.0, 3.0, 4.0, 5.0],
        "Global_reactive_power": [0.1, 0.2, 0.1, 0.2, 0.1],
        "Voltage": [230.0, 231.0, 230.5, 232.0, 231.5],
        "Global_intensity": [4.0, 8.0, 12.0, 16.0, 20.0],
        "Sub_metering_1": [0.0, 0.0, 0.0, 0.0, 0.0],
        "Sub_metering_2": [0.0, 0.0, 0.0, 0.0, 0.0],
        "Sub_metering_3": [0.0, 0.0, 0.0, 0.0, 0.0],
    }, index=idx)
    cfg = {"janela": {"inicio": "2007-02-01", "fim_exclusivo": "2008-08-01"}}
    validar_dados(df, cfg)


def test_validar_dados_falha_voltagem():
    idx = pd.date_range("2007-02-01 00:00:00", periods=2, freq="min")
    df = pd.DataFrame({
        "Global_active_power": [1.0, 2.0],
        "Global_reactive_power": [0.1, 0.2],
        "Voltage": [350.0, 231.0],  # Acima de 300V
        "Global_intensity": [4.0, 8.0],
        "Sub_metering_1": [0.0, 0.0],
        "Sub_metering_2": [0.0, 0.0],
        "Sub_metering_3": [0.0, 0.0],
    }, index=idx)
    cfg = {"janela": {"inicio": "2007-02-01", "fim_exclusivo": "2008-08-01"}}
    with pytest.raises(AssertionError):
        validar_dados(df, cfg)
