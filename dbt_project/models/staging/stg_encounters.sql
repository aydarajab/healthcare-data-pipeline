-- models/staging/stg_encounters.sql
-- Cleans and standardizes the raw encounters table.

with source as (
    select * from {{ source('raw', 'encounters') }}
),

renamed as (
    select
        encounter_id,
        patient_id,
        encounter_date,
        lower(encounter_type)                             as encounter_type,
        trim(provider_name)                               as provider_name,
        trim(specialty)                                   as specialty,
        duration_minutes,
        trim(facility_type)                               as facility_type,
        admission_date,
        discharge_date,

        -- Compute length of stay for inpatient
        case
            when admission_date is not null
             and discharge_date is not null
            then (discharge_date - admission_date)
        end                                               as length_of_stay_days,

        total_cost_usd,
        paid_amount_usd,
        round(
            coalesce(total_cost_usd, 0) - coalesce(paid_amount_usd, 0),
            2
        )                                                 as unpaid_amount_usd,

        created_at                                        as source_created_at,
        _ingested_at

    from source
    where encounter_id is not null
      and patient_id   is not null
)

select * from renamed
