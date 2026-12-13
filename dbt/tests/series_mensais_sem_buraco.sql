select serie, data, lag(data) over (partition by serie order by data) as anterior
from {{ ref('stg_sgs') }}
where serie <> 'dolar_diario'
qualify date_diff('month', anterior, data) > 1
