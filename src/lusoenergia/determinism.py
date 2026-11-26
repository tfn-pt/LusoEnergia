"""Verificação de determinismo das etapas aleatórias do projeto."""
import numpy as np
import pandas as pd
from lusoenergia.ausencias import gerar_ausencia, ensaiar_injecao
from lusoenergia.drift import injetar_anomalias


def verificar_determinismo(diario: pd.DataFrame, cfg: dict) -> dict:
    """Repete injeções de drift e ausências com a mesma seed e confirma igualdade."""
    seed = cfg["seed"]
    s1, inj1 = injetar_anomalias(
        diario["kwh"], cfg["drift"]["n_anomalias"],
        rng=np.random.default_rng([seed, 4]), fatores=cfg["drift"]["fatores"])
    s2, inj2 = injetar_anomalias(
        diario["kwh"], cfg["drift"]["n_anomalias"],
        rng=np.random.default_rng([seed, 4]), fatores=cfg["drift"]["fatores"])
    drift_ok = bool(s1.equals(s2) and inj1.equals(inj2))

    afinacao = diario.loc[:pd.Timestamp(cfg["ausencias"]["divisao"]["afinacao_fim"])]
    inicio = afinacao.dropna(subset=["kwh", "noite_kwh"]).index[0]
    duracao = cfg["ausencias"]["n_min_dias"]
    a1 = gerar_ausencia(afinacao, inicio, duracao, 0, np.random.default_rng([seed, 5]))
    a2 = gerar_ausencia(afinacao, inicio, duracao, 0, np.random.default_rng([seed, 5]))
    e1 = ensaiar_injecao(afinacao, cfg, inicio, duracao, 0, np.random.default_rng([seed, 50]))
    e2 = ensaiar_injecao(afinacao, cfg, inicio, duracao, 0, np.random.default_rng([seed, 50]))
    ausencias_ok = bool(a1.equals(a2) and e1 == e2)
    return {"drift_ok": drift_ok, "ausencias_ok": ausencias_ok,
            "ok": drift_ok and ausencias_ok}


if __name__ == "__main__":
    from lusoenergia.agg import diario as agregar_diario
    from lusoenergia.config import carregar_config
    from lusoenergia.io import carregar_dados
    cfg = carregar_config()
    df = carregar_dados(cfg)
    dias = agregar_diario(df, cfg["qualidade"]["cobertura_diaria_min"],
                          cfg["qualidade"]["falha_medicao_min"])
    res = verificar_determinismo(dias, cfg)
    if not res["ok"]:
        raise SystemExit(f"Falha de determinismo: {res}")
    print("determinism: etapas aleatórias 100% reproduzíveis com seed", cfg["seed"])
