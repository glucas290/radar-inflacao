import numpy as np
import pandas as pd

from modelos.cenarios import acumulado, leque
from modelos.sensibilidade import DEFASAGENS, efeito_12m


def serie_constante(valor: float) -> pd.Series:
    meses = pd.date_range("2020-01-01", periods=24, freq="MS")
    return pd.Series(valor, index=meses)


def test_acumulado_compoe_as_variacoes():
    assert np.isclose(acumulado([10, 10]), 21.0)


def test_leque_abre_a_partir_do_realizado():
    simulacoes = np.random.default_rng(0).normal(0.5, 0.3, (12, 5000))
    cenarios = leque(serie_constante(0.5), simulacoes)
    largura = cenarios.pessimista - cenarios.otimista

    assert len(cenarios) == 12
    assert (cenarios.otimista <= cenarios.intermediario).all()
    assert largura.iloc[-1] > largura.iloc[0]


def test_efeito_sem_persistencia_e_a_soma_das_defasagens_que_cabem():
    coeficientes = pd.Series({"ipca_1": 0.0, **{f"dolar_{k}": 0.0 for k in DEFASAGENS}})
    coeficientes["dolar_0"] = 0.1

    assert np.isclose(efeito_12m(coeficientes, "dolar"), 0.1)
