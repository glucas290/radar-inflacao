# Resultados do backtest (rodada de 13/12/2026)

Previsão feita na divulgação do IPCA anterior, cerca de 30 dias antes. Erro médio absoluto
em pontos percentuais.

| Modelo | Validação 2012-2019 | Teste 2020-2026 |
|---|---|---|
| Focus | 0,148 | 0,174 |
| Combinação (SARIMA, Ridge, LightGBM) | 0,196 | 0,265 |
| Ridge | 0,198 | 0,273 |
| SARIMA | 0,202 | 0,270 |
| LightGBM | 0,206 | 0,275 |
| Referência sazonal | 0,261 | 0,331 |

- Os modelos ganham da referência sazonal e perdem do Focus. A diferença para o Focus é
  significativa (Diebold-Mariano, p < 0,01).
- No teste, a combinação ficou mais perto que o Focus em 33% dos meses.
- A combinação foi escolhida pela validação, não pelo teste.

## A série

- ADF (p < 0,01) e KPSS (p = 0,10) indicam série estacionária.
- Dezembro, fevereiro e janeiro têm sazonalidade positiva; junho e agosto, negativa.
- SARIMA (1,0,0)(1,0,1,12) teve o menor AIC com dados até 2011.
- Ljung-Box não encontra padrão sobrando nos erros, exceto na referência sazonal.

## Limitações

- O intervalo de 80% cobriu só 65% dos meses no teste (70% na validação): está estreito
  demais e precisa ser calibrado antes de aparecer no painel.
- Os modelos não sabem de reajustes anunciados (energia, combustível, transporte), que o
  mercado acompanha.
