-- ============================================================
-- patient_summary_queries.sql
-- Portfolio-ready analytical queries against the marts layer.
-- Connect any BI tool (Metabase, Superset, Grafana, etc.)
-- to the 'marts' schema and run these.
-- ============================================================


-- ── 1. Patient count by risk tier ────────────────────────────────────────────
-- Bar chart: risk distribution across the patient population.
SELECT
    risk_tier,
    COUNT(*)                             AS patient_count,
    ROUND(AVG(composite_risk_score), 1)  AS avg_risk_score,
    ROUND(AVG(total_cost_usd), 0)        AS avg_lifetime_cost
FROM marts.patient_risk_summary
GROUP BY risk_tier
ORDER BY avg_risk_score DESC;


-- ── 2. Monthly encounter volume & revenue ────────────────────────────────────
-- Line chart: trends over time.
SELECT
    encounter_month_key,
    encounter_type,
    COUNT(*)                             AS encounter_count,
    ROUND(SUM(total_cost_usd), 0)        AS total_revenue,
    ROUND(AVG(total_cost_usd), 0)        AS avg_cost
FROM marts.fct_encounters
GROUP BY 1, 2
ORDER BY 1, 2;


-- ── 3. Top 10 diagnosis categories by encounter volume ───────────────────────
-- Horizontal bar chart.
SELECT
    primary_diagnosis_category,
    COUNT(*)                             AS encounter_count,
    ROUND(AVG(total_cost_usd), 0)        AS avg_cost_per_encounter,
    COUNT(DISTINCT patient_id)           AS unique_patients
FROM marts.fct_encounters
WHERE primary_diagnosis_category IS NOT NULL
GROUP BY 1
ORDER BY 2 DESC
LIMIT 10;


-- ── 4. Average cost by encounter type & insurance ────────────────────────────
-- Grouped bar chart.
SELECT
    encounter_type,
    insurance_type,
    COUNT(*)                             AS encounters,
    ROUND(AVG(total_cost_usd), 0)        AS avg_cost,
    ROUND(SUM(unpaid_amount_usd), 0)     AS total_unpaid
FROM marts.fct_encounters
GROUP BY 1, 2
ORDER BY 1, 3 DESC;


-- ── 5. High-risk patients — top 20 by composite score ────────────────────────
-- Sortable table for care managers.
SELECT
    p.full_name,
    p.age,
    p.age_band,
    p.gender,
    p.insurance_type,
    p.state,
    r.risk_tier,
    r.composite_risk_score,
    r.chronic_conditions,
    r.emergency_visits,
    r.total_encounters,
    r.total_cost_usd,
    r.last_encounter_date
FROM marts.dim_patients p
JOIN marts.patient_risk_summary r USING (patient_id)
ORDER BY r.composite_risk_score DESC
LIMIT 20;


-- ── 6. Gender & age distribution of inpatient stays ──────────────────────────
-- Stacked bar chart.
SELECT
    age_band,
    gender,
    COUNT(*)                             AS inpatient_stays,
    ROUND(AVG(length_of_stay_days), 1)   AS avg_los_days,
    ROUND(AVG(total_cost_usd), 0)        AS avg_cost
FROM marts.fct_encounters
WHERE encounter_type = 'inpatient'
GROUP BY 1, 2
ORDER BY 1, 2;


-- ── 7. Chronic condition prevalence by age band ───────────────────────────────
-- Heatmap or bar chart.
SELECT
    p.age_band,
    p.gender,
    ROUND(AVG(r.chronic_conditions), 2)       AS avg_chronic_conditions,
    ROUND(AVG(r.composite_risk_score), 1)     AS avg_risk_score,
    COUNT(DISTINCT p.patient_id)              AS patient_count
FROM marts.dim_patients p
JOIN marts.patient_risk_summary r USING (patient_id)
GROUP BY 1, 2
ORDER BY 1, 2;


-- ── 8. Provider workload & efficiency ────────────────────────────────────────
-- Table / scatter plot.
SELECT
    provider_name,
    specialty,
    COUNT(*)                                  AS total_encounters,
    COUNT(DISTINCT patient_id)                AS unique_patients,
    ROUND(AVG(duration_minutes), 0)           AS avg_duration_min,
    ROUND(AVG(total_cost_usd), 0)             AS avg_cost_per_encounter
FROM marts.fct_encounters
GROUP BY 1, 2
ORDER BY 3 DESC;
