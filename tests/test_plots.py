"""Testes de gravação de figuras."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lusoenergia.plots import finalize_fig


def test_finalize_fig_grava_com_titulo_e_fonte(tmp_path):
    """Guarda a figura e devolve o caminho criado."""
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    destino = finalize_fig(fig, "Teste", "dados sintéticos", tmp_path / "fig/teste.png")
    assert destino.exists()
    plt.close(fig)
