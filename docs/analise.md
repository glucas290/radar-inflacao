# Resultados do backtest (rodada de 13/12/2026)

Previsão feita na divulgação do IPCA anterior, cerca de 30 dias antes. Erro médio absoluto
em pontos percentuais.

| Modelo | Validação 2012-2019 | Teste 2020-2026 |
|---|---|---|
| Focus | 0,148 | 0,174 |
| Combinação (SARIMA, Ridge, LightGBM) | 0,188 | 0,261 |
| LightGBM | 0,189 | 0,268 |
| Ridge | 0,189 | 0,273 |
| SARIMA | 0,202 | 0,270 |
| Referência sazonal | 0,261 | 0,331 |

- Os modelos ganham da referência sazonal e perdem do Focus. A diferença para o Focus é
  significativa (Diebold-Mariano, p < 0,01).
- No teste, a combinação ficou mais perto que o Focus em 33% dos meses.
- A combinação foi escolhida pela validação, não pelo teste.

## Versão 2: variáveis e intervalo

Tudo escolhido olhando só 2012-2019.

- Entraram o mês do ano (seno e cosseno) e o índice de difusão do mês anterior. A validação
  passou de 0,196 para 0,188; no teste o ganho foi pequeno (0,265 para 0,261).
- Testei e descartei: IPCA de livres e monitorados, IC-Br, uma dummy por mês e janela
  móvel de treino.
- O intervalo de 80% era estreito (65% de cobertura no teste). Troquei por um conformal com
  os erros dos últimos 36 meses: 80% na validação e 84% no teste.

## A série

- ADF (p < 0,01) e KPSS (p = 0,10) indicam série estacionária.
- Dezembro, fevereiro e janeiro têm sazonalidade positiva; junho e agosto, negativa.
- SARIMA (1,0,0)(1,0,1,12) teve o menor AIC com dados até 2011.
- Ljung-Box não encontra padrão sobrando nos erros, exceto na referência sazonal.

## Limitações

- Os modelos não sabem de reajustes anunciados (energia, combustível, transporte), que o
  mercado acompanha.
- O intervalo é largo: cerca de 0,3 a 0,4 ponto para cada lado.
