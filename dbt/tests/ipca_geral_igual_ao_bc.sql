select f.mes, f.variacao, i.ipca
from {{ ref('fato_ipca') }} as f
inner join {{ ref('fato_indicador') }} as i using (mes)
where f.codigo_item = '0' and abs(f.variacao - i.ipca) > 0.001
