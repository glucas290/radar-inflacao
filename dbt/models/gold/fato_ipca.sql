select
    mes,
    codigo_item,
    max(valor) filter (where medida = 'variacao') as variacao,
    max(valor) filter (where medida = 'peso') as peso
from {{ ref('stg_sidra') }}
where tabela in (1419, 7060) and motivo_rejeicao is null
group by mes, codigo_item
