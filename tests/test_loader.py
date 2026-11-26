"""Testes unitários do carregador e validação de contratos."""
import pandas as pd
import pytest
from lusoenergia.io import validar_dados, ensure_raw, carregar_dados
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


COLUNAS = ["Global_active_power", "Global_reactive_power", "Voltage", "Global_intensity",
           "Sub_metering_1", "Sub_metering_2", "Sub_metering_3"]


def quadro(indice, valores=None, colunas=None):
    """Cria medições sintéticas para validar os contratos do carregador."""
    dados = valores or {c: [1.0] * len(indice) for c in COLUNAS}
    return pd.DataFrame(dados, index=indice, columns=colunas or COLUNAS, dtype="float64")


def config_janela(inicio="2007-02-01", fim="2007-02-02"):
    """Cria configuração de janela curta para testes isolados."""
    return {"janela": {"inicio": inicio, "fim_exclusivo": fim}}


def test_validar_colunas_exactas():
    """Rejeita colunas em falta ou extra."""
    df = quadro(pd.date_range("2007-02-01", periods=2, freq="min"), colunas=COLUNAS[:-1])
    with pytest.raises(AssertionError, match="colunas"):
        validar_dados(df, config_janela())


def test_validar_indice_temporal_unico_e_ordenado():
    """Rejeita timestamps duplicados e ordem temporal incorrecta."""
    idx = pd.DatetimeIndex(["2007-02-01 00:01", "2007-02-01 00:00"])
    with pytest.raises(AssertionError):
        validar_dados(quadro(idx), config_janela())


def test_validar_rejeita_timestamps_duplicados():
    """Rejeita índices com timestamps repetidos mesmo quando estão ordenados."""
    idx = pd.DatetimeIndex(["2007-02-01 00:00", "2007-02-01 00:00"])
    with pytest.raises(AssertionError, match="duplicados"):
        validar_dados(quadro(idx), config_janela())


def test_validar_exige_datetimeindex():
    """Rejeita índice que não seja temporal."""
    df = quadro(pd.Index([1, 2]))
    with pytest.raises(AssertionError, match="DatetimeIndex"):
        validar_dados(df, config_janela())


def test_validar_tipos_float64():
    """Rejeita coluna de medida com tipo não numérico float64."""
    df = quadro(pd.date_range("2007-02-01", periods=2, freq="min"))
    df["Voltage"] = df["Voltage"].astype("float32")
    with pytest.raises(AssertionError, match="float64"):
        validar_dados(df, config_janela())


def test_validar_valores_nao_negativos():
    """Rejeita valores negativos nas medidas."""
    df = quadro(pd.date_range("2007-02-01", periods=2, freq="min"))
    df.iloc[0, 0] = -1
    with pytest.raises(AssertionError, match="negativos"):
        validar_dados(df, config_janela())


def test_validar_passo_minimo_de_um_minuto():
    """Rejeita uma cadência que não contém o passo de um minuto."""
    idx = pd.DatetimeIndex(["2007-02-01 00:00", "2007-02-01 00:02"])
    with pytest.raises(AssertionError, match="60s"):
        validar_dados(quadro(idx), config_janela())


def test_validar_limites_da_janela():
    """Rejeita leituras anteriores ao início da janela."""
    idx = pd.date_range("2007-01-31 23:59", periods=2, freq="min")
    with pytest.raises(AssertionError, match="janela"):
        validar_dados(quadro(idx), config_janela())


def test_validar_contagem_igual_ao_json(tmp_path, monkeypatch):
    """Compara a contagem da janela completa com o registo de medidas."""
    import json
    idx = pd.date_range("2007-02-01", "2007-02-01 23:59", freq="min")
    df = quadro(idx)
    (tmp_path / "results").mkdir()
    (tmp_path / "results/janela_medidas.json").write_text(json.dumps({"n_linhas": 1439}))
    monkeypatch.setattr(modulo_io, "raiz_do_repo", lambda: tmp_path)
    with pytest.raises(AssertionError, match="janela_medidas"):
        validar_dados(df, config_janela())


def test_validar_frequencia_de_um_minuto():
    """Aceita timestamps com passo de exactamente um minuto."""
    idx = pd.date_range("2007-02-01", periods=2, freq="min")
    validar_dados(quadro(idx), config_janela())


def test_validar_voltagem_ate_300():
    """Rejeita tensão superior a 300 V."""
    df = quadro(pd.date_range("2007-02-01", periods=2, freq="min"))
    df.loc[:, "Voltage"] = 301.0
    with pytest.raises(AssertionError, match="Voltage"):
        validar_dados(df, config_janela())


def test_carregar_mini_ficheiro_converte_interrogacao_em_nan(tmp_path, monkeypatch):
    """Confirma que o marcador ? vira NaN na leitura e não é preenchido."""
    import hashlib
    import json

    monkeypatch.setattr(modulo_io, "raiz_do_repo", lambda: tmp_path)
    raw = tmp_path / "data/raw/household_power_consumption.txt"
    raw.parent.mkdir(parents=True)
    cabecalho = "Date;Time;Global_active_power;Global_reactive_power;Voltage;Global_intensity;Sub_metering_1;Sub_metering_2;Sub_metering_3"
    linhas = [cabecalho]
    for minuto in range(10):
        valor = "?" if minuto == 3 else "1.0"
        linhas.append(f"01/02/2007;00:0{minuto}:00;{valor};0.1;230;4;0;0;0")
    raw.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    hash_raw = hashlib.sha256(raw.read_bytes()).hexdigest()
    (tmp_path / "data/checksums.txt").write_text(f"{hash_raw}  {raw.name}\n")
    (tmp_path / "results").mkdir()
    (tmp_path / "results/janela_medidas.json").write_text(json.dumps({"n_linhas": 10}))
    cfg = {"dados": {"raw_url": "https://uci.example/data.zip",
                     "raw_ficheiro": "data/raw/household_power_consumption.txt",
                     "cache_parquet": "data/interim/minuto.parquet"},
           "janela": {"inicio": "2007-02-01", "fim_exclusivo": "2007-02-01 00:10"}}
    df = carregar_dados(cfg, usar_cache=False)
    assert len(df) == 10
    assert pd.isna(df.iloc[3]["Global_active_power"])
    assert df.iloc[4]["Global_active_power"] == 1.0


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
