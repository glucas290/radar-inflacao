import numpy as np
from scipy import stats

MINIMO_ERROS = 24
# só os erros recentes: a volatilidade do IPCA muda muito de um período para outro
JANELA = 36


def intervalo(valor: float, erros_passados: list[float], cobertura: float = 0.8) -> tuple:
    """Intervalo conformal: o tamanho vem dos erros que o modelo cometeu nos últimos meses."""
    if len(erros_passados) < MINIMO_ERROS:
        return np.nan, np.nan
    recentes = np.abs(erros_passados[-JANELA:])
    n = len(recentes)
    nivel = min(1.0, np.ceil((n + 1) * cobertura) / n)
    margem = float(np.quantile(recentes, nivel, method="higher"))
    return valor - margem, valor + margem


def diebold_mariano(erros_a, erros_b) -> tuple[float, float]:
    """Compara o erro absoluto de duas previsões um passo à frente.

    Estatística negativa: a primeira erra menos. Usa a correção de Harvey para amostra pequena.
    """
    d = np.abs(erros_a) - np.abs(erros_b)
    n = len(d)
    estatistica = d.mean() / np.sqrt(d.var(ddof=0) / n) * np.sqrt((n - 1) / n)
    p = 2 * stats.t.sf(abs(estatistica), df=n - 1)
    return float(estatistica), float(p)
