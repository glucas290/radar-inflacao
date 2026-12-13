select f.mes, sum(f.peso) as soma
from {{ ref('fato_ipca') }} as f
inner join {{ ref('dim_item') }} as d using (codigo_item)
where d.nivel = 'grupo'
group by f.mes
having abs(sum(f.peso) - 100) > 0.01
