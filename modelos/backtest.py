"""Teste andando no tempo: cada mês é previsto só com o que veio antes dele.

Uso: python -m modelos.backtest
"""

import duckdb
import mlflow
import pandas as pd

from modelos import dados as d
from modelos.avaliacao import diebold_mariano, intervalo
from modelos.previsores import ORDEM_SARIMA, PARAMETROS_LGBM, PARAMETROS_RIDGE, prever_mes

# 2008-2011 só alimenta o intervalo; o modelo é escolhido na validação e medido no teste
INICIO = "2008-01-01"
PERIODOS = {"validacao": ("2012-01-01", "2019-12-01"), "teste": ("2020-01-01", "2100-01-01")}


def rodar(dados: dict) -> pd.DataFrame:
    ultimo = dados["mensal"]["ipca"].dropna().index.max()
    tabela = d.montar_tabela(dados, ultimo)
    erros: dict[str, list] = {}
    linhas = []
    for mes in tabela.loc[INICIO:].index:
        corte, real = tabela.loc[mes, "data_corte"], tabela.loc[mes, "real"]
        focus, _ = d.focus_na_data(dados["focus"], mes, corte)
        for modelo, valor in prever_mes(tabela, mes).items():
            passados = erros.setdefault(modelo, [])
            inferior, superior = intervalo(valor, passados)
            linhas.append((mes, corte, modelo, valor, inferior, superior, real, focus))
            passados.append(real - valor)
    colunas = ["mes_referencia", "data_corte", "modelo", "valor", "inferior", "superior", "real", "focus"]
    return pd.DataFrame(linhas, columns=colunas)


def medir(previsoes: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for periodo, (inicio, fim) in PERIODOS.items():
        recorte = previsoes[previsoes.mes_referencia.between(inicio, fim)]
        for modelo, g in recorte.groupby("modelo"):
            erro, erro_focus = g.real - g.valor, g.real - g.focus
            estatistica, p = diebold_mariano(erro.to_numpy(), erro_focus.to_numpy())
            linhas.append({
                "modelo": modelo, "periodo": periodo, "meses": len(g),
                "mae": erro.abs().mean(), "mae_focus": erro_focus.abs().mean(),
                "vies": -erro.mean(), "cobertura_80": g.real.between(g.inferior, g.superior).mean(),
                "vitorias_focus": (erro.abs() < erro_focus.abs()).mean(),
                "dm": estatistica, "dm_p": p,
            })
    return pd.DataFrame(linhas)


def registrar(metricas: pd.DataFrame) -> None:
    mlflow.set_tracking_uri(f"sqlite:///{(d.BANCO.parent / 'mlflow.db').as_posix()}")
    mlflow.set_experiment("ipca_30_dias")
    parametros = {
        "sarima": {"ordem": str(ORDEM_SARIMA)},
        "ridge": PARAMETROS_RIDGE,
        "lightgbm": PARAMETROS_LGBM,
    }
    for modelo, g in metricas.groupby("modelo"):
        with mlflow.start_run(run_name=modelo):
            mlflow.log_params({"variaveis": ",".join(d.VARIAVEIS), **parametros.get(modelo, {})})
            for linha in g.itertuples():
                mlflow.log_metrics({
                    f"{linha.periodo}_mae": linha.mae,
                    f"{linha.periodo}_cobertura": linha.cobertura_80,
                    f"{linha.periodo}_dm_p": linha.dm_p,
                })


def main() -> None:
    previsoes = rodar(d.carregar())
    metricas = medir(previsoes)
    with duckdb.connect(str(d.BANCO)) as con:
        con.execute("create schema if not exists previsao")
        con.execute("create or replace table previsao.backtest as select * from previsoes")
        con.execute("create or replace table previsao.metricas as select * from metricas")
    registrar(metricas)
    print(metricas.sort_values(["periodo", "mae"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
