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
