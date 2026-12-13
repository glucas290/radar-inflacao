import pandas as pd

from modelos.alertar import montar_mensagem
from modelos.exportar import montar_placar


def placar_de_exemplo(publicado_em: str) -> pd.DataFrame:
    base = {
        "mes_referencia": "2026-12-01", "modelo": "combinacao", "data_corte": "2026-12-11",
        "inferior": 0.1, "superior": 0.9,
    }
    previsoes = pd.DataFrame([
        {**base, "versao": 1, "valor": 0.50, "data_previsao": "2026-12-13"},
        {**base, "versao": 2, "valor": 0.70, "data_previsao": "2027-01-20"},
    ])
    mes = pd.DatetimeIndex(["2026-12-01"])
    indicador = pd.DataFrame({"ipca": [0.60]}, index=mes)
    divulgacao = pd.DataFrame({"ipca_publicado_em": [pd.Timestamp(publicado_em)]}, index=mes)
    focus = pd.DataFrame({
        "mes_referencia": mes, "data_coleta": pd.Timestamp("2026-12-04"), "mediana": [0.68],
    })
    return montar_placar(previsoes, indicador, divulgacao, focus)


def test_placar_ignora_previsao_feita_depois_da_divulgacao():
    linha = placar_de_exemplo("2027-01-09").iloc[0]

    assert linha.versao == 1
    assert round(linha.erro_modelo, 2) == -0.10
    assert round(linha.erro_focus, 2) == 0.08


def test_mensagem_traz_previsao_e_resultado():
    mes, texto = montar_mensagem(placar_de_exemplo("2027-01-09"))

    assert mes == "2026-12-01"
    assert "0,50%" in texto and "real 0,60%" in texto
