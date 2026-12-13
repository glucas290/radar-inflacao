with ultimo_nome as (
    select codigo_item, arg_max(nome_item, mes) as nome_item
    from {{ ref('stg_sidra') }}
    group by codigo_item
)

select
    codigo_item,
    nome_item,
    case
        when codigo_item = '0' then 'geral'
        when length(codigo_item) = 1 then 'grupo'
        when length(codigo_item) = 2 then 'subgrupo'
        when length(codigo_item) = 4 then 'item'
        else 'subitem'
    end as nivel,
    case when codigo_item <> '0' then left(codigo_item, 1) end as codigo_grupo
from ultimo_nome
