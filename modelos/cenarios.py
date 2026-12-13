"""Cenários do IPCA acumulado em 12 meses, a partir de simulações do SARIMA.

Uso: python -m modelos.cenarios
"""

from datetime import date

import duckdb
import numpy as np
import pandas as pd

from modelos import dados as d
from modelos.prever import REGISTRO, acrescentar
from modelos.previsores import ajustar_sarima

TETO_META = 4.5
# nomes pelo efeito no bolso: otimista é inflação baixa
CENARIOS = {"otimista": 0.1, "intermediario": 0.5, "pessimista": 0.9}
VERSAO = 1


def acumulado(variacoes) -> np.ndarray:
    return (np.prod(1 + np.asarray(variacoes) / 100, axis=0) - 1) * 100


def simular(serie: pd.Series, gerador, repeticoes: int) -> np.ndarray:
    """Matriz 12 x repetições com a variação mensal simulada."""
    ajuste = ajustar_sarima(serie)
    return ajuste.simulate(12, anchor="end", repetitions=repeticoes, rng=gerador).reshape(12, -1)


def leque(serie: pd.Series, simulacoes: np.ndarray) -> pd.DataFrame:
    """Para cada mês à frente, o acumulado de 12 meses somando realizado e simulado."""
    linhas = []
    for h in range(1, 13):
        realizado = np.repeat(serie.iloc[len(serie) - 12 + h:].to_numpy()[:, None], simulacoes.shape[1], 1)
        total = acumulado(np.vstack([realizado, simulacoes[:h]]))
        linhas.append({
            "mes_referencia": serie.index[-1] + pd.DateOffset(months=h),
            "horizonte": h,
            **{nome: float(np.quantile(total, q)) for nome, q in CENARIOS.items()},
            "prob_acima_teto": float((total > TETO_META).mean()),
        })
    return pd.DataFrame(linhas)


def backtest(serie: pd.Series, gerador, inicio: str = "2005-01-01") -> pd.DataFrame:
    linhas = []
    for origem in serie.loc[inicio:].index[:-12]:
        historico = serie.loc[:origem]
        total = acumulado(simular(historico, gerador, 2000))
        posicao = len(historico)
        linhas.append({
            "origem": origem,
            **{nome: float(np.quantile(total, q)) for nome, q in CENARIOS.items()},
            "real": float(acumulado(serie.iloc[posicao:posicao + 12])),
        })
    return pd.DataFrame(linhas)


def medir(testes: pd.DataFrame) -> pd.DataFrame:
    periodos = {
        # validação: o ano previsto termina até 2019
        "validacao": testes.origem.between("2011-12-01", "2018-12-01"),
        "teste": testes.origem >= "2019-12-01",
    }
    linhas = []
    for periodo, filtro in periodos.items():
        g = testes[filtro]
        linhas.append({
            "periodo": periodo, "origens": len(g),
            "cobertura_80": g.real.between(g.otimista, g.pessimista).mean(),
            "mae_intermediario": (g.real - g.intermediario).abs().mean(),
            "largura": (g.pessimista - g.otimista).mean(),
        })
    return pd.DataFrame(linhas)


def main() -> None:
    serie = d.carregar()["mensal"]["ipca"].dropna().asfreq("MS")
    gerador = np.random.default_rng(0)
    cenarios = leque(serie, simular(serie, gerador, 20000))
    testes = backtest(serie, gerador)
    metricas = medir(testes)

    with duckdb.connect(str(d.BANCO)) as con:
        con.execute("create schema if not exists previsao")
        for nome, tabela in {"cenarios": cenarios, "cenarios_backtest": testes, "cenarios_metricas": metricas}.items():
            con.execute(f"create or replace table previsao.{nome} as select * from tabela")

    registro = cenarios.assign(
        mes_base=serie.index[-1].date().isoformat(), data_previsao=date.today().isoformat(), versao=VERSAO,
        mes_referencia=cenarios.mes_referencia.dt.date.astype(str),
    ).round(3)
    acrescentar(registro, REGISTRO.with_name("cenarios.csv"), ["mes_base", "horizonte", "versao"])

    print(cenarios.round(2).to_string(index=False))
    print(metricas.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
