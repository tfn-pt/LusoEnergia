"""Métricas e simulações para a pergunta livre de ausências."""
import math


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
