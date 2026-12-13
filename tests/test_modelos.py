import numpy as np
import pandas as pd

from modelos import dados as d
from modelos.avaliacao import diebold_mariano, intervalo
from modelos.prever import acrescentar


def dados_falsos(valor_do_futuro: float) -> dict:
    meses = pd.date_range("2000-01-01", "2012-12-01", freq="MS")
    mensal = pd.DataFrame(0.5, index=meses, columns=["ipca", "ipca15", "ipa_m", "ipa_di", "difusao"])
    mensal.loc["2012-06-01":] = valor_do_futuro
    dias = pd.date_range("2000-01-01", "2012-12-31", freq="D")
    dolar = pd.Series(2.0, index=dias)
    dolar.loc["2012-06-09":] = 2.0 + valor_do_futuro
    divulgacao = pd.DataFrame(
        {"ipca_publicado_em": meses + pd.DateOffset(months=1, days=7)}, index=meses
    )
    return {"mensal": mensal, "divulgacao": divulgacao, "dolar": dolar}


def test_variaveis_nao_enxergam_o_futuro():
    mes = pd.Timestamp("2012-06-01")
    calmo = d.variaveis_do_mes(mes, dados_falsos(0.5))
    disparado = d.variaveis_do_mes(mes, dados_falsos(9.0))

    for nome in d.VARIAVEIS:
        assert calmo[nome] == disparado[nome], nome


def test_intervalo_espera_erros_suficientes():
    assert np.isnan(intervalo(0.5, [0.1] * 23)).all()
    assert intervalo(0.5, [-0.2] * 12 + [0.2] * 12) == (0.3, 0.7)


def test_intervalo_so_olha_os_erros_recentes():
    assert intervalo(0.5, [5.0] * 50 + [0.1] * 36) == (0.4, 0.6)


def test_diebold_mariano_favorece_quem_erra_menos():
    gerador = np.random.default_rng(0)
    bom, ruim = gerador.normal(0, 0.1, 200), gerador.normal(0, 0.5, 200)

    estatistica, p = diebold_mariano(bom, ruim)

    assert estatistica < 0 and p < 0.01


def test_previsao_registrada_nao_e_reescrita(tmp_path):
    arquivo = tmp_path / "previsoes.csv"
    linha = {"mes_referencia": "2026-12-01", "modelo": "ridge", "versao": 1, "valor": 0.5}

    acrescentar(pd.DataFrame([linha]), arquivo)
    depois = acrescentar(pd.DataFrame([{**linha, "valor": 0.9}]), arquivo)

    assert depois.valor.tolist() == [0.5]
