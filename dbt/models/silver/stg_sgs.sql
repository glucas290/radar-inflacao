select
    regexp_extract(replace(filename, '\', '/'), 'sgs/([^/]+)/', 1) as serie,
    strptime(data, '%d/%m/%Y')::date as data,
    valor::double as valor
from {{ bronze('sgs/*/*.json') }}
where data is not null
