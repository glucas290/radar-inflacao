# Radar da Inflação

Previsão mensal do IPCA com dados públicos do IBGE e do Banco Central, comparada com a
expectativa do mercado (Focus).

## Estado

- [x] Ingestão (bronze)
- [x] Modelagem e testes de qualidade (silver e gold)
- [ ] Previsão e backtest
- [ ] Automação
- [ ] Painel
- [ ] Publicação

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m ingestao.ingerir
cd dbt && dbt build --profiles-dir . && cd ..
python -m pytest
```

As decisões técnicas estão em [docs/decisoes.md](docs/decisoes.md).
