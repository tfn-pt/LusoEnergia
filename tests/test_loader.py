"""Testes unitários do carregador e validação de contratos."""
import pandas as pd
import pytest
from lusoenergia.io import validar_dados, ensure_raw
import lusoenergia.io as modulo_io
from lusoenergia.config import raiz_do_repo
from pathlib import Path


def test_raiz_do_repo_independente_do_directorio_actual(tmp_path, monkeypatch):
    """Resolve a raiz do pacote quando o processo estÃ¡ noutra pasta."""
    monkeypatch.chdir(tmp_path)
    assert raiz_do_repo() == Path(__file__).resolve().parents[1]


def test_ensure_raw_descarrega_zip_e_regista_hash(tmp_path, monkeypatch):
    """Extrai o ficheiro esperado e regista o hash quando o manifesto estÃ¡ vazio."""
    from io import BytesIO
    from zipfile import ZipFile
    import hashlib

    memoria = BytesIO()
    with ZipFile(memoria, "w") as zf:
        zf.writestr("directorio/household_power_consumption.txt", "a;b\n1;2\n")

    class Resposta:
        def __enter__(self): return self
        def __exit__(self, *args): return None
        def read(self): return memoria.getvalue()

    monkeypatch.setattr(modulo_io, "raiz_do_repo", lambda: tmp_path)
    monkeypatch.setattr(modulo_io, "urlopen", lambda *args, **kwargs: Resposta())
    cfg = {"dados": {"raw_url": "https://uci.example/data.zip",
                     "raw_ficheiro": "data/raw/household_power_consumption.txt"}}
    caminho = ensure_raw(cfg)
    assert caminho.read_text(encoding="utf-8").startswith("a;b")
    assert (tmp_path / "data/checksums.txt").read_text().split()[0] == hashlib.sha256(caminho.read_bytes()).hexdigest()


def test_ensure_raw_falha_quando_hash_nao_confere(tmp_path, monkeypatch):
    """Rejeita o conteúdo quando o SHA-256 não corresponde ao manifesto."""
    monkeypatch.setattr(modulo_io, "raiz_do_repo", lambda: tmp_path)
    raw = tmp_path / "data/raw/household_power_consumption.txt"
    raw.parent.mkdir(parents=True)
    raw.write_text("dados", encoding="utf-8")
    (tmp_path / "data/checksums.txt").write_text("0" * 64 + "  household_power_consumption.txt\n")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        ensure_raw({"dados": {"raw_ficheiro": "data/raw/household_power_consumption.txt"}})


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
