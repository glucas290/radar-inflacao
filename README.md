# Radar da Inflação

Previsão mensal do IPCA com dados públicos do IBGE e do Banco Central, comparada com a
expectativa do mercado (Focus).

Projeto de estudo com dados públicos. As previsões não são recomendação de investimento.

## Estado

- [x] Ingestão (bronze)
- [x] Modelagem e testes de qualidade (silver e gold)
- [x] Previsão e backtest
- [x] Automação
- [ ] Painel
- [ ] Publicação

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pipeline            # da ingestão aos CSVs do painel, cerca de 10 minutos
python -m pytest
```

Ou com Docker:

```bash
docker build -t radar-inflacao .
docker run --rm radar-inflacao
```

## Automação

O workflow `pipeline` roda todo dia às 12h de Brasília, testa, atualiza os dados e commita
o que mudou em `publicado/`. O Power BI lê os CSVs de `publicado/powerbi/`.

O aviso no Telegram é opcional: crie um bot no @BotFather e cadastre `TELEGRAM_TOKEN` e
`TELEGRAM_CHAT_ID` nos secrets do repositório.

Resultados do backtest em [docs/analise.md](docs/analise.md). As decisões técnicas estão em [docs/decisoes.md](docs/decisoes.md).

## Dados e licença

Dados abertos do [IBGE (SIDRA)](https://sidra.ibge.gov.br) e do
[Banco Central (SGS e Expectativas)](https://dadosabertos.bcb.gov.br). Código sob licença MIT.
