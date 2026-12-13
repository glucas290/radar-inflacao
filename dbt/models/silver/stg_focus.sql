select
    Data::date as data_coleta,
    strptime(DataReferencia, '%m/%Y')::date as mes_referencia,
    Mediana::double as mediana,
    Media::double as media,
    Minimo::double as minimo,
    Maximo::double as maximo,
    numeroRespondentes::integer as respondentes
from {{ bronze('focus/ipca_mensal/*.json') }}
-- 0 = todos os respondentes dos últimos 30 dias; 1 = só os dos últimos 5 dias úteis
where baseCalculo = 0
