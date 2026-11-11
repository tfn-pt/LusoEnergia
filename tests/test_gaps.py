"""Testes unitários de identificação e classificação de lacunas."""
import pandas as pd
from lusoenergia.quality import gap_runs, classificar_lacunas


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
