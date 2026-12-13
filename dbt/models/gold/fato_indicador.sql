select
    data as mes,
    max(valor) filter (where serie = 'ipca') as ipca,
    max(valor) filter (where serie = 'ipca15') as ipca15,
    max(valor) filter (where serie = 'difusao') as difusao,
    max(valor) filter (where serie = 'ipa_m') as ipa_m,
    max(valor) filter (where serie = 'ipa_di') as ipa_di,
    max(valor) filter (where serie = 'dolar_mensal') as dolar_medio
from {{ ref('stg_sgs') }}
where serie <> 'dolar_diario'
group by data
