"""
ingest_encounters.py
Loads encounters.csv into the raw.encounters PostgreSQL table.
"""

import os
import logging
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger(__name__)

RAW_FILE = Path(__file__).parent.parent / "data" / "raw" / "encounters.csv"

CREATE_TABLE = """
CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.encounters (
    encounter_id      TEXT PRIMARY KEY,
    patient_id        TEXT,
    encounter_date    DATE,
    encounter_type    TEXT,
    provider_name     TEXT,
    specialty         TEXT,
    duration_minutes  INTEGER,
    facility_type     TEXT,
    admission_date    DATE,
    discharge_date    DATE,
    total_cost_usd    NUMERIC(12, 2),
    paid_amount_usd   NUMERIC(12, 2),
    created_at        TIMESTAMP,
    _ingested_at      TIMESTAMP DEFAULT NOW()
);
"""


def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        dbname=os.getenv("DB_NAME", "healthcare"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
    )


def ingest():
    log.info("Loading %s", RAW_FILE)
    df = pd.read_csv(RAW_FILE)

    for col in ["encounter_date", "admission_date", "discharge_date", "created_at"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    # Replace NaT with None for nullable date columns
    df = df.where(pd.notnull(df), None)

    conn = get_conn()
    with conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE)
            log.info("Table raw.encounters ready")

            rows = [tuple(row) for row in df.itertuples(index=False)]
            execute_values(
                cur,
                """
                INSERT INTO raw.encounters (
                    encounter_id, patient_id, encounter_date, encounter_type,
                    provider_name, specialty, duration_minutes, facility_type,
                    admission_date, discharge_date, total_cost_usd,
                    paid_amount_usd, created_at
                )
                VALUES %s
                ON CONFLICT (encounter_id) DO UPDATE SET
                    _ingested_at = NOW()
                """,
                rows,
            )
            log.info("Upserted %d encounter rows", len(rows))
    conn.close()
    log.info("✅ Encounters ingestion complete")


if __name__ == "__main__":
    ingest()
