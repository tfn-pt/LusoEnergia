"""Testes de estatísticas em fluxo contra operações batch."""
import numpy as np
import pandas as pd
from lusoenergia.stream import Welford, JanelaMovel, EWMA, replay, replay_dia


def test_welford_iguala_numpy_com_valores_grandes():
    """Mantém variância estável para valores grandes com pequena dispersão."""
    valores = 1e9 + np.array([0.0, 0.01, -0.01, 0.02, -0.02])
    estado = Welford()
    for valor in valores:
        estado.update(valor)
    assert np.isclose(estado.mean, valores.mean(), atol=1e-6)
    assert np.isclose(estado.var, valores.var(), rtol=1e-5, atol=1e-10)


def test_janela_movel_iguala_rolling_numpy():
    """Compara média e variância móveis com pandas em toda a série."""
    valores = pd.Series([1.0, 4.0, 2.0, 8.0, 3.0])
    estado = JanelaMovel(3)
    medias, variancias = [], []
    for valor in valores:
        estado.update(valor)
        medias.append(estado.mean)
        variancias.append(estado.var)
    assert np.allclose(medias, valores.rolling(3, min_periods=1).mean())
    assert np.allclose(variancias, valores.rolling(3, min_periods=1).var(ddof=0))


def test_ewma_iguala_pandas_adjust_false():
    """Reproduz pandas ewm adjust=False para a mesma série."""
    valores = pd.Series([1.0, 3.0, 2.0, 9.0])
    estado = EWMA(0.3)
    saidas = [estado.update(x) for x in valores]
    assert np.allclose(saidas, valores.ewm(alpha=0.3, adjust=False).mean())


def test_replay_devolve_metricas_para_cada_instante():
    """Regista estatísticas acumuladas, janela móvel e EWMA por observação."""
    serie = pd.Series([1.0, 2.0, 3.0], index=pd.date_range("2007-02-01", periods=3))
    resultado = replay(serie, janela=2, alpha=0.3)
    assert len(resultado) == len(serie)
    assert np.allclose(resultado["mean"], [1.0, 1.5, 2.0])
    assert np.allclose(resultado["ewma"], serie.ewm(alpha=0.3, adjust=False).mean())


def test_replay_dia_usa_janela_movel_de_sessenta_minutos():
    """Escolhe dia completo de maior consumo e reproduz 1440 minutos."""
    idx = pd.date_range("2007-02-01", periods=2 * 1440, freq="min")
    valores = np.r_[np.full(1440, 0.06), np.full(1440, 0.12)]
    df = pd.DataFrame({"Global_active_power": valores}, index=idx)
    cfg = {"qualidade": {"cobertura_diaria_min": 0.8, "falha_medicao_min": 360},
           "stream": {"ewma_alpha": 0.3}}
    dia, resultado = replay_dia(df, cfg)
    assert dia == idx[1440].normalize()
    assert len(resultado) == 1440
    assert np.isclose(resultado.loc[idx[1440], "janela_mean"], 0.12)
