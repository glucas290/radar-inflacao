with bruto as (
    select
        regexp_extract(replace(filename, '\', '/'), 'sidra/(\d+)/', 1)::integer as tabela,
        strptime(D3C, '%Y%m')::date as mes,
        D4C as id_sidra,
        -- o código da estrutura ("1101002.Arroz") é estável entre as tabelas; o id do SIDRA não
        case when D4C = '7169' then '0' else split_part(D4N, '.', 1) end as codigo_item,
        case when D4C = '7169' then D4N else substr(D4N, strpos(D4N, '.') + 1) end as nome_item,
        case when D2C in ('63', '355') then 'variacao' else 'peso' end as medida,
        V as valor_original
    from {{ bronze('sidra/*/*.json') }}
)

select
    *,
    -- convenção do IBGE: "-" é zero; "...", ".." e "X" são dado indisponível
    case when valor_original = '-' then 0 else try_cast(valor_original as double) end as valor,
    case
        when valor_original = '-' or try_cast(valor_original as double) is not null then null
        else 'valor indisponivel no IBGE: ' || valor_original
    end as motivo_rejeicao
from bruto
