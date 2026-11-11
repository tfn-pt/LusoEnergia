"""Funções comuns para guardar figuras do projecto."""
from pathlib import Path


def finalize_fig(fig, titulo: str, fonte: str, saida: str | Path) -> Path:
    """Aplica título e fonte e grava uma figura num caminho do repositório."""
    destino = Path(saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.suptitle(titulo)
    fig.text(0.01, 0.01, f"Fonte: {fonte}", ha="left", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    return destino
