"""Cada previsor recebe o histórico até t-1 e a linha de variáveis do mês t."""

import warnings

import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.statespace.sarimax import SARIMAX

from modelos.dados import VARIAVEIS

# ordem escolhida pelo AIC com dados até 2011 (modelos/diagnostico.py)
ORDEM_SARIMA = ((1, 0, 0), (1, 0, 1, 12))

PARAMETROS_RIDGE = {"alphas": [0.1, 1, 3, 10, 30, 100]}
PARAMETROS_LGBM = {
    "objective": "mae", "n_estimators": 200, "learning_rate": 0.03,
    "num_leaves": 7, "min_child_samples": 15, "random_state": 0, "verbose": -1,
}


def ajustar_sarima(serie: pd.Series, ordem=ORDEM_SARIMA):
    with warnings.catch_warnings():
        # avisos de convergência em algumas janelas; o resultado é conferido no backtest
        warnings.simplefilter("ignore")
        modelo = SARIMAX(serie.to_numpy(), order=ordem[0], seasonal_order=ordem[1], trend="c")
        return modelo.fit(disp=False)


def sazonal(historico: pd.DataFrame, atual: pd.Series) -> float:
    return float(atual["sazonal"])


def sarima(historico: pd.DataFrame, atual: pd.Series) -> float:
    return float(ajustar_sarima(historico["real"]).forecast(1)[0])


def ridge(historico: pd.DataFrame, atual: pd.Series) -> float:
    modelo = make_pipeline(StandardScaler(), RidgeCV(**PARAMETROS_RIDGE))
    modelo.fit(historico[VARIAVEIS], historico["real"])
    return float(modelo.predict(atual[VARIAVEIS].to_frame().T.astype(float))[0])


def lightgbm(historico: pd.DataFrame, atual: pd.Series) -> float:
    modelo = LGBMRegressor(**PARAMETROS_LGBM)
    modelo.fit(historico[VARIAVEIS], historico["real"])
    return float(modelo.predict(atual[VARIAVEIS].to_frame().T.astype(float))[0])


PREVISORES = {"sazonal": sazonal, "sarima": sarima, "ridge": ridge, "lightgbm": lightgbm}
COMBINADOS = ("sarima", "ridge", "lightgbm")


def prever_mes(tabela: pd.DataFrame, mes: pd.Timestamp) -> dict[str, float]:
    historico = tabela[tabela.index < mes]
    atual = tabela.loc[mes]
    previsoes = {nome: f(historico, atual) for nome, f in PREVISORES.items()}
    previsoes["combinacao"] = sum(previsoes[n] for n in COMBINADOS) / len(COMBINADOS)
    return previsoes
