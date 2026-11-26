"""Testes sintéticos dos resíduos temporais e alarmes ADWIN."""
import numpy as np
import pandas as pd
import pytest
from lusoenergia.drift import (sinais_abc, correr_adwin, injetar_anomalias,
                               zscore_janela, recall_por_fator, grelha_zscore)


def test_sinais_abc_separam_perfil_semanal_e_lag_sete_dias():
    """Calcula B contra o perfil semanal e C contra a semana anterior."""
    idx = pd.date_range("2007-02-01", periods=28, freq="D")
    valores = pd.Series(np.tile([1., 2., 3., 4., 5., 6., 7.], 4), index=idx)
    valores.iloc[21:] += 10
    sinais = sinais_abc(valores)
    assert sinais.loc[idx[20], "C"] == 0
    assert sinais.loc[idx[21], "C"] == 10
    assert sinais.loc[idx[21], "A"] == 11


def test_correr_adwin_sinaliza_mudanca_sintetica():
    """Emite alarme River numa série sintética com alteração sustentada."""
    idx = pd.date_range("2007-02-01", periods=300, freq="D")
    serie = pd.Series([0.0] * 150 + [10.0] * 150, index=idx)
    alarmes = correr_adwin(serie, "A")
    assert not alarmes.empty
    assert (alarmes["sinal"] == "A").all()
    assert alarmes["t"].min() >= idx[150]


def test_zscore_janela_compara_com_apenas_historia_anterior():
    """Uma observação futura usa a janela anterior, nunca dados do próprio dia."""
    serie = pd.Series([1.0, 1.0, 1.0, 4.0])
    z = zscore_janela(serie, 3)
    assert z.iloc[:3].isna().all()
    assert np.isinf(z.iloc[3])


def test_injetar_anomalias_reparte_fatores_e_separa_datas():
    """Injeta 100 valores em dados diários com distância mínima de sete dias."""
    idx = pd.date_range("2007-01-01", periods=730, freq="D")
    serie = pd.Series(10.0, index=idx)
    fatores = [0.5, 0.7, 1.3, 1.5, 2.0]
    rng = np.random.default_rng([107742, 4])
    alterada, injecoes = injetar_anomalias(serie, 100, rng=rng, fatores=fatores)
    assert len(injecoes) == 100
    assert injecoes["fator"].value_counts().to_dict() == {0.5: 20, 0.7: 20, 1.3: 20, 1.5: 20, 2.0: 20}
    assert injecoes["data"].sort_values().diff().dropna().min() >= pd.Timedelta(days=7)
    assert int((alterada != serie).sum()) == 100


def test_injetar_anomalias_rejeita_janela_curta_para_cem_injecoes():
    """Falha com diagnóstico quando a janela não suporta 100 injeções espaçadas."""
    idx = pd.date_range("2007-02-01", periods=547, freq="D")
    with pytest.raises(ValueError, match="são pedidos 100"):
        injetar_anomalias(pd.Series(1.0, index=idx), rng=np.random.default_rng([107742, 7]),
                           fatores=[0.5, 0.7, 1.3, 1.5, 2.0])


def test_recall_por_fator_devolve_ic_wilson_e_n_pequeno():
    """Calcula recall e intervalo Wilson para cada um dos cinco fatores."""
    linhas = []
    for fator in (0.5, 0.7, 1.3, 1.5, 2.0):
        for dia in pd.date_range("2007-02-01", periods=14, freq="14D"):
            linhas.append({"fator": fator, "data": dia})
    injecoes = pd.DataFrame(linhas)
    alarmes = pd.DatetimeIndex(injecoes.loc[injecoes.index % 2 == 0, "data"])
    resultado = recall_por_fator(alarmes, injecoes)
    assert len(resultado) == 5
    assert all(linha["n"] == 14 and 0 <= linha["ic95_inferior"] <= linha["recall"]
               <= linha["ic95_superior"] <= 1 for linha in resultado)


def test_grelha_zscore_mede_recall_e_falsos_alarmes_mensais():
    """Avalia cada combinação com injeções conhecidas e saída reprodutível."""
    idx = pd.date_range("2007-01-01", periods=240, freq="D")
    serie = pd.Series(10.0, index=idx)
    injetada, registo = injetar_anomalias(
        serie, 10, rng=np.random.default_rng([107742, 8]),
        fatores=[0.5, 1.5])
    resultado = grelha_zscore(injetada, registo, [7, 14], [1.5, 2.0], [0.5])
    assert len(resultado) == 4
    assert {"fa", "recall", "n_alarmes", "recall_por_fator"}.issubset(resultado)
    assert all(len(linhas) == 2 for linhas in resultado["recall_por_fator"])
    assert resultado["fa"].ge(0).all()


def test_classificar_alarmes_rotula_pico_e_contexto_de_feriado():
    """Distingue pico observado de alarme coincidente com feriado conhecido."""
    from lusoenergia.config import carregar_config
    from lusoenergia.drift import classificar_alarmes_zscore
    cfg = carregar_config()
    cfg["stream"].update({"janela_dias": 7, "ewma_alpha": 0.5})
    idx = pd.date_range("2007-02-01", periods=30, freq="D")
    valores = pd.Series(1.0, index=idx)
    valores.loc[idx[20]] = 10.0
    diario = pd.DataFrame({"kwh": valores, "cobertura": 1.0}, index=idx)
    ferias = pd.DataFrame(columns=["inicio", "fim"])
    pico = classificar_alarmes_zscore(diario, cfg, set(), ferias, 2.0, n=1)
    assert pico.iloc[0].classificacao == "real"
    assert pico.iloc[0].explicacao == "pico real"
    feriado = classificar_alarmes_zscore(diario, cfg, {idx[20].date()}, ferias, 2.0, n=1)
    assert feriado.iloc[0].classificacao == "falso"
    assert feriado.iloc[0].explicacao == "feriado"
