-- models/staging/stg_patients.sql
-- Cleans and standardizes the raw patients table.

with source as (
    select * from {{ source('raw', 'patients') }}
),

renamed as (
    select
        patient_id,
        trim(initcap(first_name))                        as first_name,
        trim(initcap(last_name))                         as last_name,
        date_of_birth,
        age,

        -- Standardize gender values
        case
            when upper(gender) = 'M'       then 'Male'
            when upper(gender) = 'F'       then 'Female'
            when upper(gender) = 'OTHER'   then 'Other'
            else 'Unknown'
        end                                              as gender,

        coalesce(ethnicity, 'Unknown')                   as ethnicity,
        upper(blood_type)                                as blood_type,
        upper(state)                                     as state,
        zip_code,
        insurance_type,
        created_at                                       as source_created_at,
        _ingested_at

    from source
    where patient_id is not null
)

select * from renamed
