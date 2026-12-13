"""Previsão do próximo IPCA. Uma previsão registrada nunca é reescrita.

O Focus não entra no registro: a API atrasa alguns dias, então a comparação é feita depois,
com a mediana da data de corte.

Uso: python -m modelos.prever
"""

from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

from modelos import dados as d
from modelos.avaliacao import intervalo
from modelos.previsores import prever_mes

REGISTRO = Path(__file__).resolve().parents[1] / "publicado" / "previsoes.csv"
# aumentar quando variáveis, modelos ou intervalo mudarem
VERSAO = 2


CHAVE = ["mes_referencia", "modelo", "versao"]


def acrescentar(novas: pd.DataFrame, arquivo: Path = REGISTRO, chave=CHAVE) -> pd.DataFrame:
    """Junta só as linhas cuja chave ainda não existe no registro."""
    if arquivo.exists():
        atual = pd.read_csv(arquivo)
        chaves = set(atual[chave].itertuples(index=False, name=None))
        novas = novas[[c not in chaves for c in novas[chave].itertuples(index=False, name=None)]]
        novas = pd.concat([atual, novas], ignore_index=True)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    novas.to_csv(arquivo, index=False)
    return novas


def main() -> None:
    dados = d.carregar()
    mes = dados["mensal"]["ipca"].dropna().index.max() + pd.DateOffset(months=1)
    tabela = d.montar_tabela(dados, mes)
    corte = tabela.loc[mes, "data_corte"]

    with duckdb.connect(str(d.BANCO), read_only=True) as con:
        passado = con.sql("select modelo, real - valor as erro from previsao.backtest").df()

    linhas = []
    for modelo, valor in prever_mes(tabela, mes).items():
        inferior, superior = intervalo(valor, passado[passado.modelo == modelo].erro.tolist())
        linhas.append({
            "mes_referencia": mes.date().isoformat(), "data_previsao": date.today().isoformat(),
            "data_corte": corte.date().isoformat(),
            "modelo": modelo, "versao": VERSAO, "valor": round(valor, 3),
            "inferior": round(inferior, 3), "superior": round(superior, 3),
        })
    acrescentar(pd.DataFrame(linhas))
    print(pd.DataFrame(linhas).to_string(index=False))


if __name__ == "__main__":
    main()
