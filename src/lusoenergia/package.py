"""Criação do ZIP de entrega sem dados pessoais em bruto nem ambientes."""
from pathlib import Path
import os
from zipfile import ZIP_DEFLATED, ZipFile

EXCLUIR_DIRS = {".git", ".venv", "venv", "node_modules", "build", "__pycache__",
                ".pytest_cache", ".ipynb_checkpoints", "raw", "interim"}


def _incluir(caminho: Path, raiz: Path) -> bool:
    """Decide se um caminho pertence ao pacote de entrega."""
    relativo = caminho.relative_to(raiz)
    if any(parte in EXCLUIR_DIRS for parte in relativo.parts):
        return False
    if relativo.parts[:2] == ("dashboard", "dist"):
        return True
    if relativo.parts[:1] == ("dist",):
        return False
    return caminho.is_file()


def ficheiros_entrega(raiz: str | Path) -> list[Path]:
    """Lista ficheiros de origem e build estático, excluindo raw e ambientes."""
    raiz = Path(raiz).resolve()
    ficheiros = []
    for atual, diretorios, nomes in os.walk(raiz):
        atual = Path(atual)
        relativo = atual.relative_to(raiz)
        if relativo == Path("."):
            diretorios[:] = [d for d in diretorios if d != "dist"]
        diretorios[:] = [d for d in diretorios if d not in EXCLUIR_DIRS]
        for nome in nomes:
            caminho = atual / nome
            if _incluir(caminho, raiz):
                ficheiros.append(caminho)
    return sorted(ficheiros)


def criar_pacote(raiz: str | Path, destino: str | Path | None = None) -> Path:
    """Cria ZIP reprodutível com caminhos relativos à raiz do projecto."""
    raiz = Path(raiz).resolve()
    destino = Path(destino) if destino else raiz / "dist/LusoEnergia_entrega.zip"
    if not destino.is_absolute():
        destino = raiz / destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destino, "w", ZIP_DEFLATED) as pacote:
        for caminho in ficheiros_entrega(raiz):
            pacote.write(caminho, caminho.relative_to(raiz).as_posix())
    return destino


if __name__ == "__main__":
    from lusoenergia.config import raiz_do_repo
    print(criar_pacote(raiz_do_repo()))
