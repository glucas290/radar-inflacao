"""Roda o projeto inteiro, na ordem. Para no primeiro passo que falhar.

Uso: python -m pipeline
"""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

PASSOS = [
    (["-m", "ingestao.ingerir"], RAIZ),
    (["-m", "dbt.cli.main", "build", "--profiles-dir", "."], RAIZ / "dbt"),
    (["-m", "modelos.backtest"], RAIZ),
    (["-m", "modelos.diagnostico"], RAIZ),
    (["-m", "modelos.cenarios"], RAIZ),
    (["-m", "modelos.sensibilidade"], RAIZ),
    (["-m", "modelos.prever"], RAIZ),
    (["-m", "modelos.exportar"], RAIZ),
    (["-m", "modelos.alertar"], RAIZ),
]


def main() -> None:
    for argumentos, pasta in PASSOS:
        print(f"\n== {argumentos[1]}", flush=True)
        subprocess.run([sys.executable, *argumentos], cwd=pasta, check=True)


if __name__ == "__main__":
    main()
