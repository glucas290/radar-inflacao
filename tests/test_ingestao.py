from datetime import date

import duckdb
import pytest

from ingestao import ingerir
from ingestao.fontes import Particao, particoes_focus, particoes_sgs


class Resposta:
    def __init__(self, dados, status=200):
        self.dados, self.status_code = dados, status

    def json(self):
        return self.dados

    def raise_for_status(self):
        assert self.status_code < 400


class Sessao:
    def __init__(self, dados, status=200):
        self.dados, self.status, self.chamadas = dados, status, 0

    def get(self, url, timeout):
        self.chamadas += 1
        return Resposta(self.dados, self.status)


@pytest.fixture
def fonte_fixa(monkeypatch):
    def definir(**kwargs):
        particao = Particao(fonte="sgs", chave="ipca/2026", url="https://exemplo", **kwargs)
        monkeypatch.setitem(ingerir.FONTES, "sgs", lambda sessao, hoje: [particao])

    return definir


def test_rodar_duas_vezes_nao_regrava(tmp_path, fonte_fixa):
    fonte_fixa()
    sessao = Sessao([{"data": "01/11/2026", "valor": "0.36"}])

    primeira = ingerir.executar(["sgs"], sessao, tmp_path)
    segunda = ingerir.executar(["sgs"], sessao, tmp_path)

    assert primeira["gravadas"] == 1
    assert segunda["gravadas"] == 0
    assert segunda["sem_mudanca"] == 1


def test_revisao_na_origem_regrava(tmp_path, fonte_fixa):
    fonte_fixa()
    ingerir.executar(["sgs"], Sessao([{"valor": "0.36"}]), tmp_path)
    depois = ingerir.executar(["sgs"], Sessao([{"valor": "0.37"}]), tmp_path)

    assert depois["gravadas"] == 1


@pytest.mark.parametrize("kwargs", [{"fechada": True}, {"versao": "2026-12-11"}])
def test_particao_conhecida_nao_e_baixada_de_novo(tmp_path, fonte_fixa, kwargs):
    fonte_fixa(**kwargs)
    sessao = Sessao([{"valor": "1"}])

    ingerir.executar(["sgs"], sessao, tmp_path)
    ingerir.executar(["sgs"], sessao, tmp_path)

    assert sessao.chamadas == 1


def test_sgs_sem_dado_no_ano_vira_particao_vazia(tmp_path, fonte_fixa):
    fonte_fixa()
    stats = ingerir.executar(["sgs"], Sessao({"erro": "sem dados"}, status=404), tmp_path)

    assert stats["linhas"] == 0


def test_execucao_fica_registrada(tmp_path, fonte_fixa):
    fonte_fixa()
    ingerir.executar(["sgs"], Sessao([]), tmp_path)

    con = duckdb.connect(str(tmp_path / "radar.duckdb"))
    assert con.execute("select status from controle.execucoes").fetchall() == [("sucesso",)]


@pytest.mark.parametrize("montar", [particoes_sgs, particoes_focus])
def test_so_o_ano_atual_e_o_anterior_ficam_abertos(montar):
    abertas = {p.chave.split("/")[1] for p in montar(None, date(2026, 12, 13)) if not p.fechada}

    assert abertas == {"2025", "2026"}
