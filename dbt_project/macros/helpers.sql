-- macros/cents_to_dollars.sql
-- Utility macro: converts integer cents to dollar amount.
{% macro cents_to_dollars(column_name) %}
    ({{ column_name }} / 100.0)::numeric(12,2)
{% endmacro %}


-- macros/clean_text.sql
-- Trims and title-cases a string column.
{% macro clean_text(column_name) %}
    trim(initcap({{ column_name }}))
{% endmacro %}


-- macros/age_band.sql
-- Consistent age banding across models.
{% macro age_band(age_column) %}
    case
        when {{ age_column }} < 18  then '0-17'
        when {{ age_column }} < 35  then '18-34'
        when {{ age_column }} < 50  then '35-49'
        when {{ age_column }} < 65  then '50-64'
        else '65+'
    end
{% endmacro %}
