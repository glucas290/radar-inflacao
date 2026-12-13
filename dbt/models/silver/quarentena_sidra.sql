select tabela, mes, codigo_item, nome_item, medida, valor_original, motivo_rejeicao
from {{ ref('stg_sidra') }}
where motivo_rejeicao is not null
