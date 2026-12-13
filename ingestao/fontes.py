"""Cada fonte é quebrada em partições: um arquivo JSON por pedaço que pode ser baixado sozinho."""

from dataclasses import dataclass
from datetime import date, datetime
from urllib.parse import quote

from ingestao.http import buscar_json


@dataclass(frozen=True)
class Particao:
    fonte: str
    chave: str
    url: str
    # data de publicação informada pela origem; None quando a API não informa
    versao: str | None = None
    # partição antiga de API sem versão: baixada uma vez só
    fechada: bool = False


# 1 e 3698 são o dólar (diário e média mensal), 190 o IPA-DI, 7450 o IPA-M, 7478 o IPCA-15
# 21379 é o índice de difusão: a fatia dos itens do IPCA que subiu
SERIES_SGS = {433: "ipca", 7478: "ipca15", 21379: "difusao", 7450: "ipa_m", 190: "ipa_di", 3698: "dolar_mensal", 1: "dolar_diario"}

# tabela do SIDRA: variáveis de variação mensal e peso
TABELAS_SIDRA = {
    1419: "63,66",    # IPCA 2012-2019
    7060: "63,66",    # IPCA 2020 em diante
    7062: "355,357",  # IPCA-15
}

# as metas de inflação começam em 1999
ANO_INICIAL = 2000


def _fechada(ano: int, hoje: date) -> bool:
    # o ano anterior ainda é baixado de novo porque recebe revisões no começo do ano seguinte
    return ano < hoje.year - 1


def particoes_sgs(sessao, hoje: date) -> list[Particao]:
    # o BC limita a janela de séries diárias, então peço um ano por vez
    return [
        Particao(
            fonte="sgs",
            chave=f"{nome}/{ano}",
            url=(
                f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json"
                f"&dataInicial=01/01/{ano}&dataFinal=31/12/{ano}"
            ),
            fechada=_fechada(ano, hoje),
        )
        for codigo, nome in SERIES_SGS.items()
        for ano in range(ANO_INICIAL, hoje.year + 1)
    ]


RECURSOS_FOCUS = {
    "ipca_mensal": "ExpectativaMercadoMensais",
    "ipca_12m": "ExpectativasMercadoInflacao12Meses",
}


def particoes_focus(sessao, hoje: date) -> list[Particao]:
    base = "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata"
    particoes = []
    for nome, recurso in RECURSOS_FOCUS.items():
        for ano in range(ANO_INICIAL, hoje.year + 1):
            filtro = f"Indicador eq 'IPCA' and Data ge '{ano}-01-01' and Data le '{ano}-12-31'"
            particoes.append(
                Particao(
                    fonte="focus",
                    chave=f"{nome}/{ano}",
                    url=f"{base}/{recurso}?$filter={quote(filtro)}&$format=json&$top=100000",
                    fechada=_fechada(ano, hoje),
                )
            )
    return particoes


def particoes_sidra(sessao, hoje: date) -> list[Particao]:
    particoes = []
    for tabela, variaveis in TABELAS_SIDRA.items():
        periodos = buscar_json(
            sessao, f"https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos"
        )
        for periodo in periodos:
            publicado = datetime.strptime(periodo["modificacao"], "%d/%m/%Y").date()
            particoes.append(
                Particao(
                    fonte="sidra",
                    chave=f"{tabela}/{periodo['id']}",
                    url=(
                        f"https://apisidra.ibge.gov.br/values/t/{tabela}/n1/all/v/{variaveis}"
                        f"/p/{periodo['id']}/c315/all"
                    ),
                    versao=publicado.isoformat(),
                )
            )
    return particoes


FONTES = {"sgs": particoes_sgs, "focus": particoes_focus, "sidra": particoes_sidra}
