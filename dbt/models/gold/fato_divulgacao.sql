with publicacao as (
    select
        split_part(chave, '/', 1)::integer as tabela,
        strptime(split_part(chave, '/', 2), '%Y%m')::date as mes,
        versao::date as publicado_em
    from {{ source('controle', 'manifesto') }}
    where fonte = 'sidra'
),

ipca as (
    select
        mes,
        publicado_em,
        -- meses republicados pelo IBGE perdem a data original
        date_diff('day', last_day(mes), publicado_em) > 20 as republicado
    from publicacao
    where tabela in (1419, 7060)
)

select
    ipca.mes,
    case when republicado then last_day(ipca.mes) + 8 else ipca.publicado_em end as ipca_publicado_em,
    republicado as ipca_data_estimada,
    previa.publicado_em as ipca15_publicado_em
from ipca
left join publicacao as previa on previa.tabela = 7062 and previa.mes = ipca.mes
