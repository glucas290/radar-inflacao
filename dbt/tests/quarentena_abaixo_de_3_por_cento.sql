select count(*) filter (where motivo_rejeicao is not null) / count(*) as proporcao
from {{ ref('stg_sidra') }}
having proporcao > 0.03
