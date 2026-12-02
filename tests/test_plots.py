"""Testes de gravação de figuras."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from lusoenergia.plots import (finalize_fig, heatmap_missing, figura_perfil_diario,
                               figura_perfil_semanal)
from lusoenergia.plots import figura_meses, figura_serie_lacunas
from lusoenergia.plots import figura_pca, figura_tsne
from lusoenergia.plots import figura_replay
from lusoenergia.plots import figura_sinais_fluxo
from lusoenergia.plots import (figura_sintese_resultados, figura_top_variaveis,
                                figura_missing_mensal, figura_consumo_mensal)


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


def test_figura_perfil_diario_grava(tmp_path):
    """Grava o perfil horário com eixo de energia iniciado em zero."""
    perfil = pd.DataFrame({"kwh": [0.1, 0.2]}, index=[0, 1])
    assert figura_perfil_diario(perfil, tmp_path / "perfil.png").exists()


def test_figura_perfil_semanal_grava(tmp_path):
    """Grava o perfil semanal com sete dias e escala honesta."""
    perfil = pd.DataFrame({"kwh": [1.0] * 7}, index=range(7))
    assert figura_perfil_semanal(perfil, tmp_path / "semanal.png").exists()


def test_figura_meses_grava_small_multiples(tmp_path):
    """Guarda painéis mensais de uma série com mais de um mês."""
    idx = pd.date_range("2007-02-01", "2007-03-02 23:59", freq="min")
    df = pd.DataFrame({"Global_active_power": [0.06] * len(idx)}, index=idx)
    assert figura_meses(df, 0.8, 360, tmp_path / "meses.png").exists()


def test_figura_serie_lacunas_grava(tmp_path):
    """Grava série com o dia abaixo da cobertura sombreado."""
    idx = pd.date_range("2007-02-01", periods=2 * 1440, freq="min")
    valores = [0.06] * len(idx)
    valores[:500] = [float('nan')] * 500
    df = pd.DataFrame({"Global_active_power": valores}, index=idx)
    assert figura_serie_lacunas(df, 0.8, 360, tmp_path / "lacunas.png").exists()


def test_figura_pca_grava(tmp_path):
    """Guarda scores com legenda de componentes principais."""
    idx = pd.date_range("2007-02-01", periods=8, freq="D")
    scores = pd.DataFrame({"pc1": range(8), "pc2": range(8, 16)}, index=idx)
    assert figura_pca(scores, tmp_path / "pca.png").exists()


def test_figura_tsne_grava(tmp_path):
    """Guarda uma projeção sem atribuir significado às distâncias."""
    coordenadas = pd.DataFrame({"tsne1": [0.0, 1.0], "tsne2": [1.0, 0.0]})
    assert figura_tsne(coordenadas, tmp_path / "tsne.png").exists()


def test_figura_replay_compara_tres_estimadores(tmp_path):
    """Grava a comparação de Welford, janela móvel e EWMA."""
    idx = pd.date_range("2007-02-01", periods=5, freq="min")
    dados = pd.DataFrame({"mean": range(5), "janela_mean": range(5),
                          "ewma": range(5)}, index=idx)
    assert figura_replay(dados, tmp_path / "replay.png").exists()


def test_figura_sinais_fluxo_desenha_abc(tmp_path):
    """Grava os três sinais temporais via finalize_fig."""
    idx = pd.date_range("2007-02-01", periods=5, freq="D")
    sinais = pd.DataFrame({"A": range(5), "B": range(5), "C": range(5)}, index=idx)
    assert figura_sinais_fluxo(sinais, tmp_path / "abc.png").exists()


def test_figura_sintese_usa_somente_dados_do_resultado_json(tmp_path):
    """Gera painel-síntese com KPI, perfil, erro e grelha do ledger fornecido."""
    resultado = {"dados": {
        "p1_qualidade": {"kpis": {"missing_pct": 1.5, "dias_sem_leituras": 2}},
        "p2_perfis": {"perfil_diario": [{"hora": 0, "kwh": 1}, {"hora": 1, "kwh": 2}]},
        "p3_previsao": {"mae_por_dobra": [{"modelo": "ridge", "mae": 0.5}]},
        "p4_fluxo": {"grelha_alarmes": [{"selecionado": True, "fa": 2.0, "recall": 0.9}]}}}
    caminho = figura_sintese_resultados(resultado, tmp_path / "sintese.png")
    assert caminho.exists() and caminho.stat().st_size > 0


def test_figura_top_variaveis_grava_barras(tmp_path):
    """Grava gráfico horizontal das três variáveis com maior efeito."""
    top = [{"nome": "Consumo de ontem", "efeito_abs": 2.4, "direcao": "aumenta"},
           {"nome": "Média 7 dias", "efeito_abs": 1.2, "direcao": "aumenta"},
           {"nome": "Feriado nacional", "efeito_abs": 0.6, "direcao": "reduz"}]
    caminho = figura_top_variaveis(top, tmp_path / "top3.png")
    assert caminho.exists() and caminho.stat().st_size > 0


def test_figura_missing_e_consumo_mensal_gravam(tmp_path):
    """Grava gráficos mensais limpos de missing e consumo com mediana."""
    idx = pd.date_range("2007-02-01", periods=60 * 1440, freq="min")
    df = pd.DataFrame({"Global_active_power": [0.5] * len(idx)}, index=idx)
    diario = pd.DataFrame({"kwh": [10.0] * 60}, index=pd.date_range("2007-02-01", periods=60, freq="D"))
    assert figura_missing_mensal(df, tmp_path / "m_miss.png").exists()
    assert figura_consumo_mensal(diario, tmp_path / "m_cons.png").exists()
