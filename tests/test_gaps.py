"""Testes unitários de identificação e classificação de lacunas."""
import pandas as pd
from lusoenergia.quality import (gap_runs, classificar_lacunas, janela_medidas,
                                missing_por_dia, consultar_falhas_dia)
from lusoenergia.quality import analisar_mascara_falhas, consultar_falhas_referencia
import lusoenergia.quality as modulo_quality


def test_gap_runs_e_escaloes():
    idx = pd.date_range("2007-02-01 00:00:00", periods=10, freq="min")
    s = pd.Series([1.0, float("nan"), float("nan"), float("nan"), 1.0, 1.0, float("nan"), 1.0, 1.0, 1.0], index=idx)

    gaps = gap_runs(s)
    assert len(gaps) == 2
    assert gaps.iloc[0]["duracao_min"] == 3
    assert gaps.iloc[0]["inicio"] == idx[1]
    assert gaps.iloc[0]["fim"] == idx[3]

    cfg = {"qualidade": {"ffill_max_min": 5, "falha_medicao_min": 360,
                         "cobertura_diaria_min": 0.80}}
    classificados = classificar_lacunas(gaps, cfg)
    assert (classificados["escalao"] == 1).all()


def test_classificar_tres_escaloes_cobertura_e_exclusao():
    """Aplica limiares configurados e marca falha longa fora das médias."""
    gaps = pd.DataFrame({
        "inicio": pd.to_datetime(["2007-02-01 00:00", "2007-02-02 00:00", "2007-02-03 00:00"]),
        "fim": pd.to_datetime(["2007-02-01 00:04", "2007-02-02 05:59", "2007-02-03 06:01"]),
        "duracao_min": [5, 360, 362],
    })
    cfg = {"qualidade": {"ffill_max_min": 5, "falha_medicao_min": 360,
                         "cobertura_diaria_min": 0.80}}
    res = classificar_lacunas(gaps, cfg)
    assert res["escalao"].tolist() == [1, 2, 3]
    assert res["falha_medicao"].tolist() == [False, False, True]
    assert res["excluir_media"].tolist() == [False, False, True]
    assert res["dia_conta"].tolist() == [True, False, False]


def test_janela_medidas_grava_seis_indicadores(tmp_path, monkeypatch):
    """Gera os campos previstos e serializa timestamps como texto ISO."""
    idx = pd.date_range("2007-02-01", periods=10, freq="min")
    df = pd.DataFrame({"Global_active_power": [1.0, 1.0, float('nan'), float('nan'), 1.0,
                                                1.0, 1.0, 1.0, 1.0, 1.0]}, index=idx)
    monkeypatch.setattr(modulo_quality, "raiz_do_repo", lambda: tmp_path)
    res = janela_medidas(df, {})
    assert set(res) == {"n_linhas", "missing_total_pct", "missing_por_variavel_pct",
                        "maior_lacuna", "dias_sem_leituras", "missing_por_mes"}
    assert res["n_linhas"] == 10
    assert res["maior_lacuna"]["duracao_min"] == 2
    assert (tmp_path / "results/janela_medidas.json").exists()


def test_missing_por_dia_calcula_percentagem():
    """Resume a fracção de NaN para cada dia observado."""
    idx = pd.date_range("2007-02-01", periods=1440, freq="min")
    df = pd.DataFrame({"a": [float('nan')] * 144 + [1.0] * 1296}, index=idx)
    assert missing_por_dia(df).iloc[0, 0] == 10.0


def test_consultar_falhas_dia_devolve_lacuna_real_sintetica():
    """Filtra lacunas que intersectam a data consultada."""
    idx = pd.date_range("2007-04-28", periods=5, freq="min")
    df = pd.DataFrame({"Global_active_power": [1.0, float('nan'), float('nan'), 1.0, 1.0]}, index=idx)
    lacunas = consultar_falhas_dia(df, "2007-04-28")
    assert lacunas["duracao_min"].tolist() == [2]


def test_analisar_mascara_compara_calendario_e_nivel_previo():
    """Resume associações observáveis sem afirmar mecanismo MCAR/MAR/MNAR."""
    idx = pd.date_range("2007-02-01", periods=6, freq="h")
    df = pd.DataFrame({"Global_active_power": [1.0, 2.0, float('nan'), 4.0, 5.0, 6.0]}, index=idx)
    res = analisar_mascara_falhas(df)
    assert res["missing_por_hora_pct"][2] == 100.0
    assert res["media_previa_missing"] == 2.0


def test_consultar_falhas_referencia_28_abril():
    """A consulta de referência encontra lacunas no dia indicado pelo plano."""
    idx = pd.date_range("2007-04-28", periods=4, freq="min")
    df = pd.DataFrame({"Global_active_power": [1.0, float('nan'), 1.0, 1.0]}, index=idx)
    assert consultar_falhas_referencia(df)["duracao_min"].tolist() == [1]


def test_missing_calendario_conta_minutos_e_classifica_estado():
    """Dia completo, dia parcial (3 min) e dia vazio recebem o estado certo."""
    from lusoenergia.quality import missing_calendario
    idx = pd.date_range("2007-02-01", periods=3 * 1440, freq="min")
    valores = [1.0] * len(idx)
    valores[1440:1443] = [float("nan")] * 3
    valores[2880:] = [float("nan")] * 1440
    cal = missing_calendario(pd.DataFrame({"a": valores, "b": valores}, index=idx))
    assert cal["min_em_falta"].tolist() == [0, 3, 1440]
    assert cal["estado"].tolist() == ["completo", "parcial", "sem_leituras"]
    assert cal["pct"].iloc[2] == 100


def test_variaveis_falham_juntas_distingue_falhas_isoladas():
    """Devolve True só quando todas as colunas falham no mesmo minuto."""
    from lusoenergia.quality import variaveis_falham_juntas
    idx = pd.date_range("2007-02-01", periods=3, freq="min")
    nan = float("nan")
    juntas = pd.DataFrame({"a": [1.0, nan, 1.0], "b": [1.0, nan, 1.0]}, index=idx)
    separadas = pd.DataFrame({"a": [1.0, nan, 1.0], "b": [1.0, 1.0, 1.0]}, index=idx)
    assert variaveis_falham_juntas(juntas) is True
    assert variaveis_falham_juntas(separadas) is False
