"""Testes de gravação de figuras."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from lusoenergia.plots import finalize_fig, heatmap_missing


def test_finalize_fig_grava_com_titulo_e_fonte(tmp_path):
    """Guarda a figura e devolve o caminho criado."""
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    destino = finalize_fig(fig, "Teste", "dados sintéticos", tmp_path / "fig/teste.png")
    assert destino.exists()
    plt.close(fig)


def test_heatmap_missing_usa_finalize_fig(tmp_path):
    """Gera o mapa por variável e dia num ficheiro de imagem."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"potencia": [float('nan')] + [1.0] * 1439}, index=idx)
    destino = heatmap_missing(df, tmp_path / "mapa.png")
    assert destino.exists()
