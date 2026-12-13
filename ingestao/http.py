import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def criar_sessao() -> requests.Session:
    # as APIs do BC e do IBGE devolvem 5xx de vez em quando
    retry = Retry(total=4, backoff_factor=2, status_forcelist=(429, 500, 502, 503, 504))
    sessao = requests.Session()
    sessao.mount("https://", HTTPAdapter(max_retries=retry))
    return sessao


def buscar_json(sessao: requests.Session, url: str):
    resposta = sessao.get(url, timeout=120)
    resposta.raise_for_status()
    return resposta.json()
