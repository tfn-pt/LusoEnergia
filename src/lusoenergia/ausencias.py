"""Métricas e simulações para a pergunta livre de ausências."""
import math
import pandas as pd


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Calcula intervalo de Wilson para uma proporção binomial."""
    if n < 0 or k < 0 or k > n:
        raise ValueError("Requer 0 <= k <= n.")
    if n == 0:
        return (float("nan"), float("nan"))
    proporcao = k / n
    denominador = 1 + z**2 / n
    centro = (proporcao + z**2 / (2 * n)) / denominador
    margem = z * math.sqrt(proporcao * (1-proporcao)/n + z**2/(4*n**2)) / denominador
    return centro - margem, centro + margem


def referencia_normal(diario: pd.DataFrame) -> pd.DataFrame:
    """Estima referência mediana centrada de 91 dias em dois passos."""
    colunas = ["kwh", "p95_kwh"]
    primeira = diario[colunas].rolling(91, center=True, min_periods=1).median()
    segunda = primeira.rolling(91, center=True, min_periods=1).median()
    return segunda.rename(columns={"kwh": "ref_kwh", "p95_kwh": "ref_p95_kwh"})
