"""Persistência dos números consumidos pelo relatório e dashboard."""
import hashlib
import json
from pathlib import Path
from lusoenergia.config import raiz_do_repo


def _valor_json(valor):
    """Converte escalares NumPy e datas para valores JSON compatíveis."""
    if hasattr(valor, "item"):
        return valor.item()
    if hasattr(valor, "isoformat"):
        return valor.isoformat()
    raise TypeError(f"Valor não serializável: {type(valor).__name__}")


def escrever_resultado(dados: dict, cfg: dict,
                       caminho: str | Path | None = None) -> Path:
    """Escreve números e hash da configuração na fonte única JSON."""
    caminho = Path(caminho) if caminho else raiz_do_repo() / "results/resultados.json"
    serial = json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str)
    contexto = {chave: cfg[chave] for chave in
                ("seed", "janela", "stream", "qualidade") if chave in cfg}
    conteudo = {"config_hash": hashlib.sha256(serial.encode()).hexdigest(),
                "contexto": contexto, "dados": dados}
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(conteudo, indent=2, default=_valor_json), encoding="utf-8")
    return caminho


def ler_resultado(caminho: str | Path | None = None) -> dict:
    """Lê resultados.json sem recalcular ou transformar os números."""
    caminho = Path(caminho) if caminho else raiz_do_repo() / "results/resultados.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


def escrever_grelha_alarmes(grelha, cfg: dict, parametros: dict,
                             caminho: str | Path | None = None) -> Path:
    """Persiste a grelha, candidatos e hash da configuração usada no ensaio."""
    caminho = Path(caminho) if caminho else raiz_do_repo() / "results/alarms_grid.json"
    serial = json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str)
    conteudo = {"config_hash": hashlib.sha256(serial.encode()).hexdigest(),
                "parametros": parametros,
                "grelha_alarmes": grelha.to_dict("records")}
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(conteudo, indent=2, default=_valor_json,
                                  allow_nan=False), encoding="utf-8")
    return caminho
