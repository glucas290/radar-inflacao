select
    Data::date as data_coleta,
    Mediana::double as mediana,
    Minimo::double as minimo,
    Maximo::double as maximo,
    numeroRespondentes::integer as respondentes
from {{ bronze('focus/ipca_12m/*.json') }}
-- Suavizada = 'N': expectativa dos 12 meses à frente sem interpolação entre os meses
where baseCalculo = 0 and Suavizada = 'N'
