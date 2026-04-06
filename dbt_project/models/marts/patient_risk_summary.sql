-- models/marts/patient_risk_summary.sql
-- Aggregated view of patient risk — ideal for dashboards or ML feature stores.

with base as (
    select * from {{ ref('fct_encounters') }}
),

diagnoses as (
    select * from {{ ref('stg_diagnoses') }}
),

per_patient as (
    select
        patient_id,
        risk_tier,
        age_band,
        gender,
        insurance_type,

        count(distinct encounter_id)                                as total_encounters,
        count(distinct case when encounter_type = 'emergency'
                            then encounter_id end)                  as emergency_visits,
        count(distinct case when encounter_type = 'inpatient'
                            then encounter_id end)                  as inpatient_stays,

        round(avg(total_cost_usd), 2)                               as avg_cost_per_encounter,
        round(sum(total_cost_usd), 2)                               as total_cost_usd,
        round(sum(unpaid_amount_usd), 2)                            as total_unpaid_usd,

        max(encounter_date)                                         as last_encounter_date,
        min(encounter_date)                                         as first_encounter_date,

        count(distinct primary_diagnosis_category)                  as distinct_dx_categories

    from base
    group by 1, 2, 3, 4, 5
),

chronic_counts as (
    select
        patient_id,
        sum(case when is_chronic  then 1 else 0 end)                as chronic_conditions,
        sum(case when not is_resolved then 1 else 0 end)            as active_conditions,
        count(distinct icd10_code)                                  as total_distinct_codes
    from diagnoses
    group by 1
),

final as (
    select
        pp.patient_id,
        pp.risk_tier,
        pp.age_band,
        pp.gender,
        pp.insurance_type,

        pp.total_encounters,
        pp.emergency_visits,
        pp.inpatient_stays,
        pp.avg_cost_per_encounter,
        pp.total_cost_usd,
        pp.total_unpaid_usd,
        pp.last_encounter_date,
        pp.first_encounter_date,
        pp.distinct_dx_categories,

        coalesce(cc.chronic_conditions, 0)                          as chronic_conditions,
        coalesce(cc.active_conditions, 0)                           as active_conditions,
        coalesce(cc.total_distinct_codes, 0)                        as total_distinct_icd10,

        -- Composite risk score (0-100) for downstream ML/BI
        least(100, round(
            (coalesce(cc.chronic_conditions, 0) * 15)
            + (pp.emergency_visits * 10)
            + (pp.inpatient_stays  * 8)
            + (least(pp.total_encounters, 20) * 2)
            + (coalesce(pp.total_cost_usd, 0) / 10000)
        , 0))                                                        as composite_risk_score,

        current_timestamp                                           as dbt_updated_at

    from per_patient pp
    left join chronic_counts cc using (patient_id)
)

select * from final
order by composite_risk_score desc
