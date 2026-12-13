with limites as (
    select min(mes) as inicio, (select max(mes_referencia) from {{ ref('fato_focus') }}) as fim
    from {{ ref('fato_indicador') }}
),

meses as (
    select unnest(generate_series(inicio, fim, interval 1 month))::date as mes
    from limites
)

select mes, year(mes) as ano, month(mes) as numero_mes
from meses
