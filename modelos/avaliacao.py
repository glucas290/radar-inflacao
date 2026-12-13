import numpy as np
from scipy import stats

MINIMO_ERROS = 24


def intervalo(valor: float, erros_passados: list[float], cobertura: float = 0.8) -> tuple:
    """Intervalo a partir dos erros (real - previsto) que o modelo já cometeu."""
    if len(erros_passados) < MINIMO_ERROS:
        return np.nan, np.nan
    cauda = (1 - cobertura) / 2
    baixo, alto = np.quantile(erros_passados, [cauda, 1 - cauda])
    return valor + float(baixo), valor + float(alto)


def diebold_mariano(erros_a, erros_b) -> tuple[float, float]:
    """Compara o erro absoluto de duas previsões um passo à frente.

    Estatística negativa: a primeira erra menos. Usa a correção de Harvey para amostra pequena.
    """
    d = np.abs(erros_a) - np.abs(erros_b)
    n = len(d)
    estatistica = d.mean() / np.sqrt(d.var(ddof=0) / n) * np.sqrt((n - 1) / n)
    p = 2 * stats.t.sf(abs(estatistica), df=n - 1)
    return float(estatistica), float(p)
