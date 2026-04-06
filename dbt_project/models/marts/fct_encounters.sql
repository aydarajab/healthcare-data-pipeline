-- models/marts/fct_encounters.sql
-- Fact table: one row per encounter, joined with patient and primary diagnosis.

with encounters as (
    select * from {{ ref('stg_encounters') }}
),

patients as (
    select
        patient_id,
        age_band,
        gender,
        insurance_type,
        risk_tier
    from {{ ref('dim_patients') }}
),

primary_dx as (
    select
        encounter_id,
        icd10_code                                     as primary_icd10_code,
        diagnosis_description                          as primary_diagnosis,
        diagnosis_category                             as primary_diagnosis_category,
        severity                                       as primary_severity
    from {{ ref('stg_diagnoses') }}
    where is_primary = true
),

final as (
    select
        e.encounter_id,
        e.patient_id,
        p.gender,
        p.age_band,
        p.insurance_type,
        p.risk_tier,

        e.encounter_date,
        date_part('year',  e.encounter_date)::int       as encounter_year,
        date_part('month', e.encounter_date)::int       as encounter_month,
        to_char(e.encounter_date, 'YYYY-MM')            as encounter_month_key,

        e.encounter_type,
        e.provider_name,
        e.specialty,
        e.facility_type,
        e.duration_minutes,
        e.length_of_stay_days,

        e.total_cost_usd,
        e.paid_amount_usd,
        e.unpaid_amount_usd,

        dx.primary_icd10_code,
        dx.primary_diagnosis,
        dx.primary_diagnosis_category,
        dx.primary_severity,

        current_timestamp                               as dbt_updated_at

    from encounters e
    left join patients p using (patient_id)
    left join primary_dx dx using (encounter_id)
)

select * from final
