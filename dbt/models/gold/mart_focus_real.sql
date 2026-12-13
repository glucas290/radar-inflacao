-- última expectativa do mercado antes de o IBGE divulgar cada mês
with real as (
    select d.mes, d.ipca_publicado_em, i.ipca as ipca_real
    from {{ ref('fato_divulgacao') }} as d
    inner join {{ ref('fato_indicador') }} as i using (mes)
)

select
    r.mes,
    r.ipca_publicado_em,
    f.data_coleta,
    f.mediana as focus_mediana,
    r.ipca_real,
    round(f.mediana - r.ipca_real, 4) as erro
from real as r
inner join {{ ref('fato_focus') }} as f
    on f.mes_referencia = r.mes and f.data_coleta < r.ipca_publicado_em
qualify row_number() over (partition by r.mes order by f.data_coleta desc) = 1
