"""Análise da série: decomposição, estacionariedade, ordem do SARIMA e resíduos.

Uso: python -m modelos.diagnostico   (os resíduos exigem o backtest já rodado)
"""

import itertools
import warnings

import duckdb
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import adfuller, kpss

from modelos import dados as d
from modelos.previsores import ajustar_sarima


def main() -> None:
    serie = d.carregar()["mensal"]["ipca"].dropna()

    partes = STL(serie.asfreq("MS"), period=12, robust=True).fit()
    decomposicao = pd.DataFrame({
        "mes": serie.index, "ipca": serie.to_numpy(), "tendencia": partes.trend.to_numpy(),
        "sazonalidade": partes.seasonal.to_numpy(), "residuo": partes.resid.to_numpy(),
    })

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        print(f"ADF p={adfuller(serie)[1]:.4f} (abaixo de 0,05 indica estacionária)")
        print(f"KPSS p={kpss(serie, nlags='auto')[1]:.4f} (acima de 0,05 indica estacionária)")

    treino = serie[:"2011-12-01"]
    candidatas = [
        ((p, 0, q), (sp, 0, sq, 12))
        for p, q, sp, sq in itertools.product((0, 1, 2), (0, 1), (0, 1), (0, 1))
    ]
    aic = sorted((ajustar_sarima(treino, o).aic, o) for o in candidatas)
    print("menores AIC:", [(round(a, 1), o) for a, o in aic[:3]])

    print("sazonalidade média por mês:")
    print(decomposicao.groupby(decomposicao.mes.dt.month).sazonalidade.mean().round(2).to_string())

    with duckdb.connect(str(d.BANCO)) as con:
        con.execute("create schema if not exists previsao")
        con.execute("create or replace table previsao.decomposicao as select * from decomposicao")
        backtest = con.sql(
            "select modelo, real - valor as erro from previsao.backtest "
            "where mes_referencia >= '2012-01-01' order by modelo, mes_referencia"
        ).df()
    for modelo, g in backtest.groupby("modelo"):
        p = acorr_ljungbox(g.erro, lags=[12]).lb_pvalue.iloc[0]
        print(f"Ljung-Box {modelo}: p={p:.4f} (abaixo de 0,05 sobra padrão nos erros)")


if __name__ == "__main__":
    main()
