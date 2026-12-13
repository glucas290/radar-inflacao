"""Ingestão da camada bronze: grava o JSON das APIs que é novo ou mudou.

Uso: python -m ingestao.ingerir [--fontes sgs focus sidra]
"""

import argparse
import hashlib
import json
import logging
import time
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

import duckdb
import requests

from ingestao.fontes import FONTES, Particao
from ingestao.http import criar_sessao

RAIZ_DADOS = Path(__file__).resolve().parents[1] / "data"

log = logging.getLogger("ingestao")

DDL = """
create schema if not exists controle;

create table if not exists controle.manifesto (
    fonte      varchar not null,
    chave      varchar not null,
    versao     varchar,
    hash       varchar not null,
    linhas     bigint not null,
    caminho    varchar not null,
    baixado_em timestamptz not null,
    primary key (fonte, chave)
);

create table if not exists controle.execucoes (
    execucao_id  varchar primary key,
    inicio       timestamptz not null,
    fim          timestamptz,
    duracao_s    double,
    status       varchar not null,
    verificadas  integer,
    gravadas     integer,
    sem_mudanca  integer,
    puladas      integer,
    linhas       bigint,
    erro         varchar
);
"""


def precisa_buscar(particao: Particao, anterior: tuple | None, existe: bool) -> bool:
    if anterior is None or not existe:
        return True
    if particao.versao is not None:
        return particao.versao != anterior[0]
    return not particao.fechada


def caminho_bronze(raiz: Path, particao: Particao) -> Path:
    return raiz / "bronze" / particao.fonte / f"{particao.chave}.json"


def extrair_registros(fonte: str, resposta) -> list:
    if fonte == "focus":
        return resposta["value"]
    if fonte == "sidra":
        return resposta[1:]  # a primeira linha é o cabeçalho
    return resposta


def baixar(sessao, particao: Particao) -> list:
    resposta = sessao.get(particao.url, timeout=120)
    # o SGS responde 404 quando não há dado no intervalo (virada de ano)
    if particao.fonte == "sgs" and resposta.status_code == 404:
        return []
    resposta.raise_for_status()
    return extrair_registros(particao.fonte, resposta.json())


def executar(fontes: list[str], sessao=None, raiz: Path = RAIZ_DADOS, hoje: date | None = None) -> dict:
    sessao = sessao or criar_sessao()
    hoje = hoje or date.today()
    raiz.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(raiz / "radar.duckdb"))
    con.execute(DDL)

    execucao_id = str(uuid.uuid4())
    t0 = time.monotonic()
    con.execute(
        "insert into controle.execucoes (execucao_id, inicio, status) values (?, ?, 'executando')",
        [execucao_id, datetime.now(timezone.utc)],
    )
    stats = dict(verificadas=0, gravadas=0, sem_mudanca=0, puladas=0, linhas=0)
    status, erro = "sucesso", None

    try:
        manifesto = {
            (fonte, chave): (versao, hash_)
            for fonte, chave, versao, hash_ in con.execute(
                "select fonte, chave, versao, hash from controle.manifesto"
            ).fetchall()
        }
        for nome in fontes:
            particoes = FONTES[nome](sessao, hoje)
            log.info("%s: %d partições", nome, len(particoes))
            for particao in particoes:
                stats["verificadas"] += 1
                destino = caminho_bronze(raiz, particao)
                anterior = manifesto.get((particao.fonte, particao.chave))
                if not precisa_buscar(particao, anterior, destino.exists()):
                    stats["puladas"] += 1
                    continue

                registros = baixar(sessao, particao)
                conteudo = json.dumps(registros, ensure_ascii=False, sort_keys=True).encode()
                hash_ = hashlib.sha256(conteudo).hexdigest()
                igual = anterior is not None and anterior[1] == hash_ and destino.exists()
                if igual:
                    stats["sem_mudanca"] += 1
                else:
                    destino.parent.mkdir(parents=True, exist_ok=True)
                    # escrita em arquivo temporário para não deixar JSON pela metade
                    parcial = destino.with_suffix(".tmp")
                    parcial.write_bytes(conteudo)
                    parcial.replace(destino)
                    stats["gravadas"] += 1
                    stats["linhas"] += len(registros)

                con.execute(
                    "insert or replace into controle.manifesto values (?, ?, ?, ?, ?, ?, ?)",
                    [
                        particao.fonte, particao.chave, particao.versao, hash_, len(registros),
                        destino.relative_to(raiz).as_posix(), datetime.now(timezone.utc),
                    ],
                )
    except (requests.RequestException, ValueError, KeyError, OSError, duckdb.Error) as e:
        status, erro = "erro", f"{type(e).__name__}: {e}"
        raise
    finally:
        con.execute(
            """
            update controle.execucoes set
                fim = ?, duracao_s = ?, status = ?, verificadas = ?, gravadas = ?,
                sem_mudanca = ?, puladas = ?, linhas = ?, erro = ?
            where execucao_id = ?
            """,
            [
                datetime.now(timezone.utc), round(time.monotonic() - t0, 1), status,
                stats["verificadas"], stats["gravadas"], stats["sem_mudanca"],
                stats["puladas"], stats["linhas"], erro, execucao_id,
            ],
        )
        con.close()
        log.info("execução %s: %s %s", execucao_id[:8], status, stats)
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fontes", nargs="+", choices=list(FONTES), default=list(FONTES))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    executar(args.fontes)


if __name__ == "__main__":
    main()
