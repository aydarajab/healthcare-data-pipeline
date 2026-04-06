-- tests/assert_no_future_encounter_dates.sql
-- Fails if any encounter date is in the future.

select
    encounter_id,
    encounter_date
from {{ ref('stg_encounters') }}
where encounter_date > current_date
