-- models/marts/dim_patients.sql
-- Dimension table: one row per patient, enriched with age bands & risk tier.

with patients as (
    select * from {{ ref('stg_patients') }}
),

encounter_stats as (
    select
        patient_id,
        count(*)                                        as total_encounters,
        sum(total_cost_usd)                             as total_cost_usd,
        max(encounter_date)                             as last_encounter_date,
        min(encounter_date)                             as first_encounter_date
    from {{ ref('stg_encounters') }}
    group by 1
),

diagnosis_stats as (
    select
        patient_id,
        count(distinct icd10_code)                      as distinct_diagnosis_count,
        sum(case when is_chronic then 1 else 0 end)     as chronic_condition_count
    from {{ ref('stg_diagnoses') }}
    group by 1
),

final as (
    select
        p.patient_id,
        p.first_name,
        p.last_name,
        p.first_name || ' ' || p.last_name             as full_name,
        p.date_of_birth,
        p.age,

        -- Age bucketing
        case
            when p.age < 18  then '0-17'
            when p.age < 35  then '18-34'
            when p.age < 50  then '35-49'
            when p.age < 65  then '50-64'
            else '65+'
        end                                             as age_band,

        p.gender,
        p.ethnicity,
        p.blood_type,
        p.state,
        p.zip_code,
        p.insurance_type,

        coalesce(e.total_encounters, 0)                 as total_encounters,
        coalesce(e.total_cost_usd, 0)                   as lifetime_cost_usd,
        e.first_encounter_date,
        e.last_encounter_date,
        coalesce(d.distinct_diagnosis_count, 0)         as distinct_diagnosis_count,
        coalesce(d.chronic_condition_count, 0)          as chronic_condition_count,

        -- Simple risk tier heuristic
        case
            when coalesce(d.chronic_condition_count, 0) >= 3
              or coalesce(e.total_encounters, 0) >= 10  then 'High'
            when coalesce(d.chronic_condition_count, 0) >= 1
              or coalesce(e.total_encounters, 0) >= 4   then 'Medium'
            else 'Low'
        end                                             as risk_tier,

        p.source_created_at,
        current_timestamp                               as dbt_updated_at

    from patients p
    left join encounter_stats e using (patient_id)
    left join diagnosis_stats d using (patient_id)
)

select * from final
