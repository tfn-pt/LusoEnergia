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
from lusoenergia.plots import figura_sintese_resultados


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


def test_figuras_horario_tipo_dia_e_submedicoes_gravam(tmp_path):
    """Grava as novas figuras de contraste semanal e composição de submedições."""
    from lusoenergia.plots import figura_horario_tipo_dia, figura_submedicoes_mensal
    perfil_tipo = pd.DataFrame({"hora": [0, 1], "dia_util": [0.5, 0.4], "fim_de_semana": [0.9, 0.7]})
    reparticao = {"mensal": [{"mes": "2007-02", "cozinha_kwh": 2.0, "lavandaria_kwh": 2.0,
                              "aquecimento_kwh": 8.0, "resto_kwh": 12.0}]}
    assert figura_horario_tipo_dia(perfil_tipo, tmp_path / "tipo.png").exists()
    assert figura_submedicoes_mensal(reparticao, tmp_path / "sub.png").exists()


def test_figuras_previsao_e_ausencias_resultados_gravam(tmp_path):
    """Gera figuras dedicadas de previsão e ausências a partir de resultados JSON."""
    from lusoenergia.plots import figura_previsao_resultados, figura_ausencias_resultados
    resultado = {"dados": {
        "p1_qualidade": {"kpis": {"consumo_medio_diario": 26.2}},
        "p3_previsao": {
            "resumo_veredicto": {"modelo": "ridge_filter", "erro_kwh": 6.0, "referencia_kwh": 6.6, "melhoria_pct": 9.2},
            "previsto_vs_real": [{"data": "2008-07-01T00:00:00", "real": 20.0, "previsto": 19.5, "baseline": 21.0, "dobra": 5, "modelo": "ridge_filter"}],
            "mae_por_dobra": [{"dobra": 1, "modelo": "ridge_filter", "mae": 5.5}, {"dobra": 1, "modelo": "baseline_lag", "mae": 6.2}],
        },
        "ausencias": {
            "episodios": [{"inicio": "2007-02-24T00:00:00", "fim": "2007-02-26T00:00:00", "kwh_dia": [9.0, 8.5, 8.8], "fracao_normal": 0.35, "em_ferias": True}],
            "pistas_baixo_consumo": [{"inicio": "2007-02-24T00:00:00", "fim": "2007-02-26T00:00:00", "n_dias": 3, "media_kwh": 8.8, "em_ferias": True}],
        },
    }}
    assert figura_previsao_resultados(resultado, tmp_path / "prev.png").exists()
    assert figura_ausencias_resultados(resultado, tmp_path / "aus.png").exists()


def test_classe_falha_segue_os_tres_escaloes_e_dia_vazio():
    """0, ≤5 min, ≤6 h, >6 h e dia inteiro recebem classes 0 a 4."""
    from lusoenergia.plots import classe_falha
    assert [classe_falha(m) for m in (0, 5, 6, 360, 361, 1440)] == [0, 1, 2, 2, 3, 4]


def test_heatmap_missing_calendario_com_varias_variaveis_e_meses(tmp_path):
    """Desenha o calendário de falhas com dois meses e duas variáveis."""
    idx = pd.date_range("2007-02-27", periods=4 * 1440, freq="min")
    valores = [1.0] * len(idx)
    valores[1440:2880] = [float("nan")] * 1440
    df = pd.DataFrame({"Global_active_power": valores, "Voltage": valores}, index=idx)
    assert heatmap_missing(df, tmp_path / "cal.png").exists()


def test_rotulo_eixo_pca_usa_horas_da_leitura():
    """Sem leitura devolve o nome; com leitura inclui variância e horas."""
    from lusoenergia.plots import rotulo_eixo_pca
    assert rotulo_eixo_pca(None, "PC1") == "PC1"
    texto = rotulo_eixo_pca({"variancia_pct": 22.4, "horas_mais": [21], "horas_menos": [13]}, "PC1")
    assert "22.4%" in texto and "21h" in texto and "13h" in texto


def test_figura_pca_loadings_e_pca_com_leituras_gravam(tmp_path):
    """Grava a figura explicativa dos loadings e o mapa com eixos legendados."""
    from lusoenergia.plots import figura_pca_loadings
    leitura = {"pc": "PC1", "variancia_pct": 20.0, "loadings": [0.1] * 12 + [-0.1] * 12,
               "horas_mais": [0], "horas_menos": [23], "alto": "a", "baixo": "b"}
    assert figura_pca_loadings([leitura], tmp_path / "load.png").exists()
    idx = pd.date_range("2007-02-01", periods=8, freq="D")
    scores = pd.DataFrame({"pc1": range(8), "pc2": range(8, 16)}, index=idx)
    assert figura_pca(scores, tmp_path / "pca2.png", [leitura, leitura]).exists()


def test_figuras_previsao_por_dobra_e_submedicoes_gravam(tmp_path):
    """Gera os gráficos simples do NB03 a partir de métricas sintéticas."""
    from lusoenergia.plots import figura_delta_submedicoes, figura_erro_dobras
    metricas = pd.DataFrame({"dobra": [1, 1, 2, 2], "modelo": ["ridge_filter", "baseline_lag"] * 2,
                             "mae": [5.0, 6.0, 7.0, 6.5]})
    assert figura_erro_dobras(metricas, tmp_path / "dobras.png").exists()
    delta = pd.DataFrame({"dobra": [1, 2], "delta_mae": [0.1, -0.05]})
    assert figura_delta_submedicoes(delta, tmp_path / "delta.png").exists()
