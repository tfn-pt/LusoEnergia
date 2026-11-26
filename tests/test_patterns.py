"""Testes do diagnóstico exploratório com drill-down horário e padrões ocultos."""
import pandas as pd
from lusoenergia.patterns import (diagnosticar_pico_diario, perfil_horario_tipo_dia,
                                  reparticao_submedicoes, resumo_mensal_homologo,
                                  blocos_baixo_consumo)


def test_diagnosticar_pico_compara_mesmo_dia_semana_e_detalha_horas():
    """Localiza consumo máximo e devolve horário, submedidas e amostra semanal."""
    idx = pd.date_range("2007-02-05", periods=14 * 1440, freq="min")
    potencia = [0.06] * len(idx)
    potencia[7 * 1440:8 * 1440] = [0.12] * 1440
    df = pd.DataFrame({"Global_active_power": potencia, "Sub_metering_1": 60,
                       "Sub_metering_2": 120, "Sub_metering_3": 180}, index=idx)
    cfg = {"qualidade": {"cobertura_diaria_min": 0.8, "falha_medicao_min": 360}}
    resultado = diagnosticar_pico_diario(df, cfg)
    assert resultado["resumo"]["data"] == idx[7 * 1440].normalize()
    assert resultado["resumo"]["n_mesmo_dia_semana"] == 2
    assert len(resultado["horas"]) == 24
    assert resultado["submedidas"]["sub_metering_3_kwh"] == 259.2


def test_perfil_horario_tipo_dia_separa_util_e_fim_de_semana():
    """Calcula perfis horários distintos entre dias úteis e fins de semana."""
    idx = pd.date_range("2007-02-05", periods=7 * 1440, freq="min")
    pot = [1.2 if ts.dayofweek >= 5 else 0.6 for ts in idx]
    df = pd.DataFrame({"Global_active_power": pot}, index=idx)
    res = perfil_horario_tipo_dia(df, 0.8, 360)
    assert len(res) == 24
    assert res["fim_de_semana"].mean() > res["dia_util"].mean()
    assert res["diferenca_pct"].round(1).eq(100.0).all()


def test_reparticao_submedicoes_soma_cem_por_cento():
    """Divide o consumo pelas três submedições e calcula o resto não submedido."""
    idx = pd.date_range("2007-02-01", periods=3, freq="D")
    diario = pd.DataFrame({"kwh": [20.0, 20.0, 20.0], "cozinha_kwh": [2.0, 2.0, 2.0],
                           "lavandaria_kwh": [2.0, 2.0, 2.0], "aquecimento_kwh": [6.0, 6.0, 6.0]}, index=idx)
    res = reparticao_submedicoes(diario)
    assert round(sum(item["pct"] for item in res["global"]), 5) == 100.0
    resto = next(i for i in res["global"] if i["id"] == "resto")
    assert resto["pct"] == 50.0


def test_resumo_mensal_homologo_compara_mesmo_mes_entre_anos():
    """Compara o mesmo mês civil entre dois anos distintos."""
    idx = pd.to_datetime(["2007-02-01", "2007-02-02", "2008-02-01", "2008-02-02"])
    diario = pd.DataFrame({"kwh": [20.0, 20.0, 25.0, 25.0]}, index=idx)
    res = resumo_mensal_homologo(diario)
    assert len(res["mensal"]) == 2
    assert len(res["homologo"]) == 1
    assert res["homologo"][0]["variacao_pct"] == 25.0


def test_blocos_baixo_consumo_sinaliza_cozinha_zero_e_ferias():
    """Identifica sequências abaixo do limiar e associa férias pelo calendário."""
    idx = pd.date_range("2007-02-20", periods=6, freq="D")
    diario = pd.DataFrame({"kwh": [25.0, 8.0, 9.0, 8.5, 25.0, 26.0],
                           "cozinha_kwh": [1.0, 0.0, 0.0, 0.0, 1.0, 1.0]}, index=idx)
    ferias = pd.DataFrame([{"inicio": "2007-02-20", "fim": "2007-02-28"}])
    blocos = blocos_baixo_consumo(diario, ferias, limiar_kwh=12.0, min_dias=2)
    assert len(blocos) == 1
    assert blocos[0]["n_dias"] == 3
    assert blocos[0]["cozinha_zero"] is True
    assert blocos[0]["em_ferias"] is True


def test_estacao_usa_meses_meteorologicos_do_calendario():
    """Dezembro a fevereiro é inverno; junho a agosto é verão."""
    from lusoenergia.patterns import estacao
    rotulos = estacao(["2007-12-15", "2008-02-29", "2007-04-01", "2007-07-10", "2007-10-31"])
    assert rotulos.tolist() == ["inverno", "inverno", "primavera", "verão", "outono"]


def test_faixas_estacoes_cobre_a_janela_sem_buracos():
    """As faixas são contínuas, com fim exclusivo, e o inverno junta dois anos no rótulo."""
    from lusoenergia.patterns import faixas_estacoes
    faixas = faixas_estacoes("2007-02-01", "2008-08-01")
    assert faixas[0]["inicio"] == "2007-02-01" and faixas[-1]["fim"] == "2008-08-01"
    assert all(a["fim"] == b["inicio"] for a, b in zip(faixas, faixas[1:]))
    assert faixas[0]["rotulo"] == "inverno 2006/07"
    assert [f["estacao"] for f in faixas].count("inverno") == 2
    assert sum(f["n_dias"] for f in faixas) == 547
