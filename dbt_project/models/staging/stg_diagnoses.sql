-- models/staging/stg_diagnoses.sql
-- Cleans and standardizes the raw diagnoses table.

with source as (
    select * from {{ source('raw', 'diagnoses') }}
),

renamed as (
    select
        diagnosis_id,
        encounter_id,
        patient_id,
        upper(trim(icd10_code))                          as icd10_code,
        trim(description)                                as diagnosis_description,
        initcap(trim(category))                          as diagnosis_category,
        diagnosis_rank,
        lower(severity)                                  as severity,

        -- Cast string booleans safely
        case when chronic_flag  = true then true else false end as is_chronic,
        case when resolved_flag = true then true else false end as is_resolved,

        -- Primary diagnosis flag
        case when diagnosis_rank = 1 then true else false end   as is_primary,

        diagnosed_date,
        created_at                                       as source_created_at,
        _ingested_at

    from source
    where diagnosis_id  is not null
      and encounter_id  is not null
      and patient_id    is not null
)

select * from renamed
