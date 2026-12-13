{% macro bronze(padrao) -%}
    read_json('{{ env_var("DADOS_DIR", "../data") }}/bronze/{{ padrao }}', union_by_name = true, filename = true)
{%- endmacro %}
