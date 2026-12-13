"""Monta as variáveis de cada mês usando só o que era público na data de corte.

A data de corte do mês t é a divulgação do IPCA de t-1, cerca de 30 dias antes do
número que se quer prever.
"""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

BANCO = Path(__file__).resolve().parents[1] / "data" / "radar.duckdb"

VARIAVEIS = [
    "ipca_1", "ipca_2", "ipca_12", "media_3", "sazonal",
    "ipca15_1", "ipa_m_1", "ipa_di_2", "dolar_var",
    "difusao_1", "mes_sin", "mes_cos",
]


def carregar(banco: Path = BANCO) -> dict[str, pd.DataFrame]:
    with duckdb.connect(str(banco), read_only=True) as con:
        return {
            "mensal": con.sql("select * from gold.fato_indicador order by mes").df().set_index("mes"),
            "divulgacao": con.sql("select * from gold.fato_divulgacao").df().set_index("mes"),
            "dolar": con.sql(
                "select data, valor from silver.stg_sgs where serie = 'dolar_diario' order by data"
            ).df().set_index("data")["valor"],
            "focus": con.sql("select * from gold.fato_focus order by data_coleta").df(),
        }


def data_de_corte(mes: pd.Timestamp, divulgacao: pd.DataFrame) -> pd.Timestamp:
    anterior = mes - pd.DateOffset(months=1)
    if anterior in divulgacao.index:
        return pd.Timestamp(divulgacao.loc[anterior, "ipca_publicado_em"])
    # antes de 2012 não há data de divulgação; o IBGE publica por volta do dia 8
    return mes + pd.Timedelta(days=7)


def variacao_dolar(dolar: pd.Series, corte: pd.Timestamp) -> float:
    janela = pd.Timedelta(days=30)
    recente = dolar[(dolar.index > corte - janela) & (dolar.index <= corte)]
    antes = dolar[(dolar.index > corte - 2 * janela) & (dolar.index <= corte - janela)]
    return (recente.mean() / antes.mean() - 1) * 100


def variaveis_do_mes(mes: pd.Timestamp, dados: dict) -> dict:
    mensal = dados["mensal"]

    def valor(coluna: str, atras: int) -> float:
        return mensal[coluna].get(mes - pd.DateOffset(months=atras), np.nan)

    corte = data_de_corte(mes, dados["divulgacao"])
    mesmos_meses = [valor("ipca", 12 * anos) for anos in range(1, 6)]
    return {
        "mes": mes,
        "data_corte": corte,
        "ipca_1": valor("ipca", 1),
        "ipca_2": valor("ipca", 2),
        "ipca_12": valor("ipca", 12),
        "media_3": np.mean([valor("ipca", k) for k in (1, 2, 3)]),
        "sazonal": np.nanmean(mesmos_meses),
        "ipca15_1": valor("ipca15", 1),
        "ipa_m_1": valor("ipa_m", 1),
        # o IPA-DI de t-1 sai perto da data de corte; uso o de t-2 para não arriscar
        "ipa_di_2": valor("ipa_di", 2),
        "dolar_var": variacao_dolar(dados["dolar"], corte),
        "difusao_1": valor("difusao", 1),
        "mes_sin": np.sin(2 * np.pi * mes.month / 12),
        "mes_cos": np.cos(2 * np.pi * mes.month / 12),
        "real": valor("ipca", 0),
    }


def montar_tabela(dados: dict, ate: pd.Timestamp) -> pd.DataFrame:
    meses = pd.date_range("2001-01-01", ate, freq="MS")
    return pd.DataFrame([variaveis_do_mes(m, dados) for m in meses]).set_index("mes")


def focus_na_data(focus: pd.DataFrame, mes: pd.Timestamp, corte: pd.Timestamp) -> tuple:
    linhas = focus[(focus.mes_referencia == mes) & (focus.data_coleta <= corte)]
    if linhas.empty:
        return np.nan, None
    ultima = linhas.iloc[-1]
    return float(ultima.mediana), ultima.data_coleta
