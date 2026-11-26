"""Estatísticas incrementais para séries de consumo em fluxo."""
from collections import deque
import numpy as np
import pandas as pd


class Welford:
    """Calcula média e variância populacional online com estabilidade numérica."""
    def __init__(self):
        self.n = 0
        self.mean = 0.0
        self.m2 = 0.0

    def update(self, valor: float) -> float:
        """Adiciona uma observação e devolve a média actualizada."""
        self.n += 1
        delta = valor - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (valor - self.mean)
        return self.mean

    @property
    def var(self) -> float:
        """Devolve a variância populacional observada até ao momento."""
        return self.m2 / self.n if self.n else 0.0


class JanelaMovel:
    """Mantém média e variância populacional numa janela limitada."""
    def __init__(self, n: int):
        if n < 1:
            raise ValueError("A janela tem de conter pelo menos um valor.")
        self.n = n
        self.valores = deque(maxlen=n)

    def update(self, valor: float) -> float:
        """Adiciona um valor à janela e devolve a média actual."""
        self.valores.append(float(valor))
        return self.mean

    @property
    def mean(self) -> float:
        """Devolve a média dos valores actualmente na janela."""
        return float(np.mean(self.valores)) if self.valores else 0.0

    @property
    def var(self) -> float:
        """Devolve a variância populacional dos valores da janela."""
        return float(np.var(self.valores)) if self.valores else 0.0


class EWMA:
    """Calcula média móvel exponencial com actualização em fluxo."""
    def __init__(self, alpha: float):
        if not 0 < alpha <= 1:
            raise ValueError("alpha tem de pertencer a (0, 1].")
        self.alpha = alpha
        self.value = None

    def update(self, valor: float) -> float:
        """Actualiza a média exponencial e devolve o valor corrente."""
        self.value = float(valor) if self.value is None else (
            self.alpha * valor + (1 - self.alpha) * self.value)
        return self.value


def replay(serie: pd.Series, janela: int, alpha: float) -> pd.DataFrame:
    """Reproduz valores em Welford, janela móvel e EWMA."""
    welford, movel, ewma = Welford(), JanelaMovel(janela), EWMA(alpha)
    linhas = []
    for valor in serie:
        welford.update(float(valor))
        movel.update(float(valor))
        linhas.append({"mean": welford.mean, "var": welford.var,
                       "janela_mean": movel.mean, "ewma": ewma.update(float(valor))})
    return pd.DataFrame(linhas, index=serie.index)


def replay_dia(df: pd.DataFrame, cfg: dict) -> tuple[pd.Timestamp, pd.DataFrame]:
    """Reproduz o dia completo de maior consumo com janela móvel de 60 min."""
    from lusoenergia.agg import diario
    dados = diario(df, cfg["qualidade"]["cobertura_diaria_min"],
                   cfg["qualidade"]["falha_medicao_min"])
    completos = df["Global_active_power"].notna().resample("D").sum().eq(1440)
    dia = dados.loc[completos.reindex(dados.index, fill_value=False), "kwh"].idxmax()
    minuto = df.loc[dia:dia + pd.Timedelta(days=1) - pd.Timedelta(minutes=1),
                    "Global_active_power"]
    return dia, replay(minuto, 60, cfg["stream"]["ewma_alpha"])
