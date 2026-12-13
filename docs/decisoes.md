# Decisões técnicas

## Bronze em JSON, um arquivo por partição

Guardo a resposta de cada API como veio, sem tratar tipos. Se a regra da silver mudar,
reprocesso sem baixar de novo.

Partições: ano (BC: SGS e Focus) e mês por tabela (IBGE).

## Como sei o que mudou

- IBGE: a API de períodos informa a data de publicação de cada mês. Só baixo quando ela
  muda. Essa data também serve para o backtest saber o que já era público.
- BC: não há data de versão. Anos antigos são baixados uma vez; o atual e o anterior são
  pedidos de novo e só regravados se o hash do conteúdo mudar.

A alternativa era baixar tudo sempre. São poucos megabytes, mas seriam centenas de
chamadas por dia em API pública, sem necessidade.

## Chave do item pelo código da estrutura

As tabelas 1419 (2012-2019) e 7060 (2020 em diante) usam ids diferentes para alguns itens.
Uso o código do nome ("1101002.Arroz") como chave e o nome mais recente como rótulo.

## Símbolos do IBGE e quarentena

"-" é zero e entra como zero. "...", ".." e "X" são dado indisponível: a linha fica em
`silver.quarentena_sidra` com o motivo. Um teste falha se passar de 3% das linhas.

## Data de divulgação estimada

O backtest precisa saber quando cada número ficou público. Uso a data informada pelo IBGE,
mas os meses republicados depois perderam a original. Quando ela passa de 20 dias do fim do
mês, estimo como fim do mês + 8 dias e marco em `ipca_data_estimada`.

## Contra o que o modelo compete

`gold.mart_focus_real` guarda a mediana do Focus na véspera de cada divulgação, que é a
comparação mais difícil. No backtest, cada previsão é comparada ao Focus da mesma data.

## Registro de previsões com versão

Previsão publicada não é reescrita. Quando o modelo muda, a nova previsão entra com outra
versão e a antiga continua no arquivo.

## Saída em CSV no próprio repositório

O Power BI lê os arquivos direto do GitHub, sem servidor, banco na nuvem ou gateway. São
menos de 3 MB e o histórico do Git mostra quando cada previsão entrou. A alternativa,
publicar em um banco na nuvem, traria conta, custo e credencial para um dado público.

## Agendamento no GitHub Actions

Gratuito em repositório público. Airflow exigiria um servidor para rodar uma vez por dia.
