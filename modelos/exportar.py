"""Gera os CSVs que o Power BI lê e o placar das previsões registradas.

Uso: python -m modelos.exportar
"""

from pathlib import Path

import duckdb
import pandas as pd

from modelos import dados as d
from modelos.prever import REGISTRO

DESTINO = Path(__file__).resolve().parents[1] / "publicado" / "powerbi"

TABELAS = {
    "dim_calendario": "select * from gold.dim_calendario order by mes",
    "dim_item": "select * from gold.dim_item order by codigo_item",
    "fato_ipca": "select * from gold.fato_ipca order by mes, codigo_item",
    "fato_indicador": "select * from gold.fato_indicador order by mes",
    "focus_real": "select * from gold.mart_focus_real order by mes",
    "backtest": "select * from previsao.backtest order by mes_referencia, modelo",
    "metricas": "select * from previsao.metricas order by periodo, modelo",
    "cenarios": "select * from previsao.cenarios order by horizonte",
    "cenarios_metricas": "select * from previsao.cenarios_metricas order by periodo",
    "sensibilidade": "select * from previsao.sensibilidade order by fator",
    "decomposicao": "select * from previsao.decomposicao order by mes",
}


def montar_placar(previsoes: pd.DataFrame, indicador: pd.DataFrame, divulgacao: pd.DataFrame,
                  focus: pd.DataFrame) -> pd.DataFrame:
    """Para cada mês e modelo vale a última versão registrada antes de o IBGE divulgar."""
    linhas = []
    for (mes_texto, modelo), grupo in previsoes.groupby(["mes_referencia", "modelo"]):
        mes = pd.Timestamp(mes_texto)
        if mes in divulgacao.index:
            publicado = pd.Timestamp(divulgacao.loc[mes, "ipca_publicado_em"])
            grupo = grupo[pd.to_datetime(grupo.data_previsao) < publicado]
        if grupo.empty:
            continue
        ultima = grupo.sort_values("versao").iloc[-1]
        valor_focus, _ = d.focus_na_data(focus, mes, pd.Timestamp(ultima.data_corte))
        real = indicador.ipca.get(mes)
        linhas.append({
            "mes_referencia": mes_texto, "modelo": modelo, "versao": ultima.versao,
            "previsto": ultima.valor, "inferior": ultima.inferior, "superior": ultima.superior,
            "focus": valor_focus, "real": real,
            "erro_modelo": None if pd.isna(real) else ultima.valor - real,
            "erro_focus": None if pd.isna(real) else valor_focus - real,
        })
    return pd.DataFrame(linhas)


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    dados = d.carregar()
    with duckdb.connect(str(d.BANCO), read_only=True) as con:
        tabelas = {nome: con.sql(consulta).df() for nome, consulta in TABELAS.items()}
    tabelas["placar"] = montar_placar(
        pd.read_csv(REGISTRO), dados["mensal"], dados["divulgacao"], dados["focus"]
    )
    for nome, tabela in tabelas.items():
        # arredondar evita commit por diferença na 12ª casa entre máquinas
        numericas = tabela.select_dtypes("number").columns
        tabela.round(dict.fromkeys(numericas, 4)).to_csv(DESTINO / f"{nome}.csv", index=False, date_format="%Y-%m-%d")
        print(f"{nome}: {len(tabela)} linhas")


if __name__ == "__main__":
    main()
