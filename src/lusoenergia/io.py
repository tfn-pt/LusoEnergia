"""Módulo de entrada e saída (IO) e verificação de integridade."""
import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile
import pandas as pd
from lusoenergia.config import raiz_do_repo


def ensure_raw(cfg: dict) -> Path:
    """Garante existência do raw e confere SHA-256 contra checksums.txt."""
    raiz = raiz_do_repo()
    raw_path = raiz / cfg["dados"]["raw_ficheiro"]
    chk_path = raiz / "data" / "checksums.txt"

    descarregado = not raw_path.exists()
    if descarregado:
        try:
            with urlopen(cfg["dados"]["raw_url"], timeout=60) as resposta:
                conteudo = resposta.read()
            try:
                with ZipFile(BytesIO(conteudo)) as arquivo_zip:
                    membro = next(n for n in arquivo_zip.namelist() if n.endswith(raw_path.name))
                    conteudo = arquivo_zip.read(membro)
            except (BadZipFile, StopIteration):
                pass
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            temporario = raw_path.with_suffix(raw_path.suffix + ".tmp")
            temporario.write_bytes(conteudo)
            raw_path = temporario
        except Exception as erro:
            raise RuntimeError(f"Falha ao obter dados de {cfg['dados']['raw_url']}: {erro}") from erro

    sha256 = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    if not chk_path.exists() or chk_path.stat().st_size == 0:
        import warnings
        warnings.warn("checksums.txt vazio; a registar o SHA-256 do raw obtido.", UserWarning)
        chk_path.parent.mkdir(parents=True, exist_ok=True)
        chk_path.write_text(f"{sha256}  {raw_path.name.removesuffix('.tmp')}\n", encoding="utf-8")
    else:
        esperado = chk_path.read_text(encoding="utf-8").split()[0]
        if sha256 != esperado:
            if descarregado:
                raw_path.unlink()
            raise ValueError(f"SHA-256 mismatch! Obtido: {sha256}, Esperado: {esperado}")
    if descarregado:
        destino = raiz / cfg["dados"]["raw_ficheiro"]
        raw_path.replace(destino)
        raw_path = destino
    return raw_path


def validar_dados(df: pd.DataFrame, cfg: dict) -> None:
    """Aplica os 7 asserts do contrato de dados da Bíblia."""
    cols_esp = [
        "Global_active_power", "Global_reactive_power", "Voltage",
        "Global_intensity", "Sub_metering_1", "Sub_metering_2", "Sub_metering_3"
    ]
    assert all(c in df.columns for c in cols_esp), "Colunas em falta."
    assert all(df[c].dtype == "float64" for c in cols_esp), "Colunas não são float64."

    assert isinstance(df.index, pd.DatetimeIndex), "Índice tem de ser DatetimeIndex."
    assert df.index.is_monotonic_increasing, "Índice temporal não é monótono crescente."
    assert df.index.is_unique, "Existem timestamps duplicados."

    assert (df.dropna() >= 0).all().all(), "Valores negativos detetados."
    v_valida = df["Voltage"].dropna()
    assert (v_valida >= 0).all() and (v_valida <= 300).all(), "Voltage fora de [0, 300]."

    diffs = df.index.to_series().diff().dropna()
    if not diffs.empty:
        assert diffs.min() >= pd.Timedelta(seconds=60), "Frequência menor que 60s."

    inicio = pd.Timestamp(cfg["janela"]["inicio"])
    fim = pd.Timestamp(cfg["janela"]["fim_exclusivo"])
    assert df.index.min() >= inicio and df.index.max() < fim, "Timestamps fora da janela."


def carregar_dados(cfg: dict, usar_cache: bool = True) -> pd.DataFrame:
    """Lê, tipa, filtra na janela e devolve DataFrame minute-level."""
    raiz = raiz_do_repo()
    parquet_path = raiz / cfg["dados"]["cache_parquet"]

    if usar_cache and parquet_path.exists():
        df = pd.read_parquet(parquet_path)
        validar_dados(df, cfg)
        return df

    raw_path = raiz / cfg["dados"]["raw_ficheiro"]
    df = pd.read_csv(raw_path, sep=";", na_values=["?"], low_memory=False)
    df["dt"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d/%m/%Y %H:%M:%S")
    df = df.drop(columns=["Date", "Time"]).set_index("dt").sort_index()

    cols_num = [
        "Global_active_power", "Global_reactive_power", "Voltage",
        "Global_intensity", "Sub_metering_1", "Sub_metering_2", "Sub_metering_3"
    ]
    df[cols_num] = df[cols_num].astype("float64")

    df = df[(df.index >= cfg["janela"]["inicio"]) & (df.index < cfg["janela"]["fim_exclusivo"])].copy()
    validar_dados(df, cfg)

    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(parquet_path)
    return df
