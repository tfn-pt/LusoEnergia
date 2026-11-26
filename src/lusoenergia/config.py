"""Módulo de configuração do projeto LusoEnergia."""
from pathlib import Path
import yaml


def raiz_do_repo() -> Path:
    """Procura a raiz do repositório procurando por pyproject.toml."""
    atual = Path(__file__).resolve().parent
    for pasta in [atual, *atual.parents]:
        if (pasta / "pyproject.toml").exists():
            return pasta
    return atual


def carregar_config() -> dict:
    """Lê configs/config.yaml a partir da raiz do repositório."""
    caminho = raiz_do_repo() / "configs" / "config.yaml"
    with open(caminho, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
