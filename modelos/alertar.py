"""Avisa no Telegram quando há uma previsão para um mês novo.

Precisa de TELEGRAM_TOKEN e TELEGRAM_CHAT_ID no ambiente; sem eles só mostra a mensagem.
"""

import os
from pathlib import Path

import pandas as pd
import requests

PUBLICADO = Path(__file__).resolve().parents[1] / "publicado"
ULTIMO = PUBLICADO / "ultimo_alerta.txt"


def numero(valor: float) -> str:
    return f"{valor:.2f}%".replace(".", ",")


def montar_mensagem(placar: pd.DataFrame) -> tuple[str, str]:
    """Devolve o mês da previsão mais nova e o texto do aviso."""
    principal = placar[placar.modelo == "combinacao"].sort_values("mes_referencia")
    nova = principal.iloc[-1]
    partes = [
        f"Radar da Inflação\nPrevisão para {nova.mes_referencia[:7]}: {numero(nova.previsto)} "
        f"(Focus {numero(nova.focus)})"
    ]
    fechados = principal.dropna(subset=["real"])
    if not fechados.empty:
        anterior = fechados.iloc[-1]
        partes.append(
            f"Resultado de {anterior.mes_referencia[:7]}: real {numero(anterior.real)}, "
            f"modelo {numero(anterior.previsto)}, Focus {numero(anterior.focus)}"
        )
    return nova.mes_referencia, "\n\n".join(partes)


def enviar(token: str, chat: str, texto: str) -> None:
    resposta = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": texto}, timeout=30,
    )
    # sem raise_for_status: a mensagem de erro levaria o token para o log
    if not resposta.ok:
        raise RuntimeError(f"Telegram respondeu {resposta.status_code}")


def main() -> None:
    mes, texto = montar_mensagem(pd.read_csv(PUBLICADO / "powerbi" / "placar.csv"))
    if ULTIMO.exists() and ULTIMO.read_text().strip() == mes:
        print("nada novo para avisar")
        return
    token, chat = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print("Telegram não configurado. Mensagem:\n" + texto)
        return
    enviar(token, chat, texto)
    ULTIMO.write_text(mes + "\n")


if __name__ == "__main__":
    main()
