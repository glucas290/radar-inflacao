# Radar da Inflação

Previsão mensal do IPCA com dados públicos do IBGE e do Banco Central, comparada com a
expectativa do mercado (Focus).

Projeto de estudo com dados públicos. As previsões não são recomendação de investimento.

## Estado

- [x] Ingestão (bronze)
- [x] Modelagem e testes de qualidade (silver e gold)
- [x] Previsão e backtest
- [x] Automação
- [x] Painel
- [ ] Publicação

## Painel

Projeto Power BI em `powerbi/` (abrir `Radar da Inflacao.pbip` no Power BI Desktop e clicar
em **Atualizar**). Os dados vêm dos CSVs públicos deste repositório, sem credencial.

| Tela | Pergunta que responde |
|---|---|
| Resumo | Quanto a inflação vai subir? |
| Vilões do mês | O que mais pesou no mês, por grupo e produto |
| Quanto subiu? | Quanto um produto subiu contra a inflação geral |
| O filme dos preços | Como cada grupo se moveu em dois anos |
| Cenários | Onde a inflação pode estar em um ano |
| Sua inflação | Quanto ela pesa com os seus gastos |
| Placar | Quem acertou mais, o modelo ou o mercado |

Há ainda uma tela vertical (`celular`), feita para abrir no telefone. Ela fica fora do menu.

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
