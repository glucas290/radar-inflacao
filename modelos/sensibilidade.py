"""E se o dólar ou o atacado mudarem? Efeito no IPCA de 12 meses.

Uma regressão por fator: IPCA mensal contra o fator no mês e nos 5 anteriores. Juntos, o
IPA-M absorve o efeito do câmbio (o atacado já carrega o dólar) e o efeito do dólar some;
separados, cada um mede o efeito total. Por isso os dois efeitos não se somam.

Mede o quanto as séries andaram juntas, não causa e efeito.

Uso: python -m modelos.sensibilidade
"""

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

from modelos import dados as d

DEFASAGENS = range(6)
FATORES = ("dolar", "ipa_m")


def montar(mensal: pd.DataFrame, fator: str) -> tuple[pd.DataFrame, pd.Series]:
    fatores = pd.DataFrame({
        "dolar": mensal.dolar_medio.pct_change() * 100,
        "ipa_m": mensal.ipa_m,
    })
    x = {"ipca_1": mensal.ipca.shift(1)}
    for k in DEFASAGENS:
        x[f"{fator}_{k}"] = fatores[fator].shift(k)
    x = pd.DataFrame(x)
    for mes in range(2, 13):
        x[f"mes_{mes}"] = (mensal.index.month == mes).astype(float)
    base = sm.add_constant(x).assign(y=mensal.ipca).dropna()
    return base.drop(columns="y"), base.y


def efeito_12m(coeficientes: pd.Series, fator: str) -> float:
    """Pontos no IPCA de 12 meses para +1% do fator, espalhado igualmente nos 12 meses."""
    choque, resposta, total = 1 / 12, 0.0, 0.0
    for mes in range(12):
        direto = sum(coeficientes[f"{fator}_{k}"] for k in DEFASAGENS if k <= mes) * choque
        resposta = direto + coeficientes["ipca_1"] * resposta
        total += resposta
    return float(total)


def estimar(mensal: pd.DataFrame, sorteios: int = 4000) -> pd.DataFrame:
    gerador = np.random.default_rng(0)
    linhas = []
    for fator in FATORES:
        x, y = montar(mensal, fator)
        ajuste = sm.OLS(y, x).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
        amostras = pd.DataFrame(
            gerador.multivariate_normal(ajuste.params, ajuste.cov_params(), sorteios), columns=x.columns
        )
        distribuicao = amostras.apply(efeito_12m, axis=1, fator=fator)
        linhas.append({
            "fator": fator, "efeito_por_ponto": efeito_12m(ajuste.params, fator),
            "inferior": distribuicao.quantile(0.1), "superior": distribuicao.quantile(0.9),
            "r2": ajuste.rsquared,
        })
    return pd.DataFrame(linhas)


def main() -> None:
    mensal = d.carregar()["mensal"].asfreq("MS").dropna(subset=["ipca"])
    sensibilidade = estimar(mensal)
    with duckdb.connect(str(d.BANCO)) as con:
        con.execute("create schema if not exists previsao")
        con.execute("create or replace table previsao.sensibilidade as select * from sensibilidade")
    print(sensibilidade.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
