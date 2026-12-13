# Radar da Inflação

Previsão mensal do IPCA com dados públicos do IBGE e do Banco Central, comparada com a
expectativa do mercado (Focus).

Projeto de estudo com dados públicos. As previsões não são recomendação de investimento.

### ▶ [Abrir o painel interativo](https://app.powerbi.com/view?r=eyJrIjoiMGFjZjMyN2EtZmIxYS00YTY1LTgzNjctMjFkOTk4ZjdlZDU3IiwidCI6ImU2OWJmYmEwLTQwZjQtNDMwMi1hZjc4LTJjNTkxYTU3ZmFmYiJ9)

Publicado no Power BI: abre no navegador, sem login, e é atualizado todo dia.
No telefone, use a [versão para celular](https://app.powerbi.com/view?r=eyJrIjoiMGFjZjMyN2EtZmIxYS00YTY1LTgzNjctMjFkOTk4ZjdlZDU3IiwidCI6ImU2OWJmYmEwLTQwZjQtNDMwMi1hZjc4LTJjNTkxYTU3ZmFmYiJ9&pageName=celular).

![Resumo](docs/img/01-resumo.png)

<details>
<summary>Ver as outras telas</summary>

**Vilões do mês**

![Vilões do mês](docs/img/02-viloes.png)

**Quanto subiu?**

![Quanto subiu?](docs/img/03-quanto.png)

**Meu carrinho**

![Meu carrinho](docs/img/04-carrinho.png)

**O filme dos preços**

![O filme dos preços](docs/img/05-filme.png)

**Cenários (com o dólar 10% mais caro)**

![Cenários](docs/img/06-cenarios.png)

**Seu palpite**

![Seu palpite](docs/img/07-palpite.png)

**Meu dinheiro**

![Meu dinheiro](docs/img/08-dinheiro.png)

**Sua inflação**

![Sua inflação](docs/img/09-sua.png)

**Placar**

![Placar](docs/img/10-placar.png)

**Celular**

<img src="docs/img/11-celular.png" alt="Telas de celular: visão geral e simulações" width="600">

</details>

## Como funciona

```mermaid
flowchart LR
    A[APIs do IBGE<br>e do Banco Central] --> B[Bronze<br>JSON como veio]
    B --> C[Silver<br>tipagem e quarentena]
    C --> D[Gold<br>modelo estrela]
    D --> E[Modelos<br>previsão e cenários]
    E --> F[CSVs no<br>repositório]
    F --> G[Painel<br>Power BI]
```

## Painel

Projeto Power BI em `powerbi/` (abrir `Radar da Inflacao.pbip` no Power BI Desktop e clicar
em **Atualizar**). Os dados vêm dos CSVs públicos deste repositório, sem credencial.

| Tela | Pergunta que responde |
|---|---|
| Resumo | Quanto a inflação vai subir? |
| Vilões do mês | O que mais pesou no mês, por grupo e produto |
| Quanto subiu? | Quanto um produto subiu contra a inflação geral |
| Meu carrinho | Qual é a inflação dos produtos que você compra |
| O filme dos preços | Como cada grupo se moveu em dois anos |
| Cenários | Onde a inflação pode estar em um ano |
| Seu palpite | Qual a chance de o próximo IPCA passar do seu chute |
| Meu dinheiro | Se o salário acompanhou a inflação e quanto o gasto vai pesar em um ano |
| Sua inflação | Quanto ela pesa com os seus gastos |
| Placar | Quem acertou mais, o modelo ou o mercado |

Há ainda duas telas verticais, feitas para o telefone e fora do menu: `celular` (visão geral)
e `celular_simular` (palpite, salário e carrinho).

A chance mostrada em **Seu palpite** é a fração dos meses testados em que o erro do modelo
levaria o IPCA acima do valor escolhido.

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
o que mudou em `publicado/`. O Power BI lê os CSVs de `publicado/powerbi/` e é atualizado
pelo Power BI Service no início da tarde.

O aviso no Telegram é opcional: crie um bot no @BotFather e cadastre `TELEGRAM_TOKEN` e
`TELEGRAM_CHAT_ID` nos secrets do repositório.

Resultados do backtest em [docs/analise.md](docs/analise.md). As decisões técnicas estão em [docs/decisoes.md](docs/decisoes.md).

## Stack

Python · SQL · dbt · DuckDB · statsmodels · scikit-learn · LightGBM · MLflow · pytest ·
GitHub Actions · Docker · Power BI (DAX, Power Query, TMDL / PBIP)

## Andamento

- [x] Ingestão (bronze)
- [x] Modelagem e testes de qualidade (silver e gold)
- [x] Previsão e backtest
- [x] Automação
- [x] Painel
- [x] Publicação

## Dados e licença

Dados abertos do [IBGE (SIDRA)](https://sidra.ibge.gov.br) e do
[Banco Central (SGS e Expectativas)](https://dadosabertos.bcb.gov.br). Código sob licença MIT.
