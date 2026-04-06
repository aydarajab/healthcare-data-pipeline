"""
ingest_patients.py
Loads patients.csv into the raw.patients PostgreSQL table.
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

RAW_FILE = Path(__file__).parent.parent / "data" / "raw" / "patients.csv"

CREATE_TABLE = """
CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.patients (
    patient_id      TEXT PRIMARY KEY,
    first_name      TEXT,
    last_name       TEXT,
    date_of_birth   DATE,
    age             INTEGER,
    gender          TEXT,
    ethnicity       TEXT,
    blood_type      TEXT,
    state           TEXT,
    zip_code        TEXT,
    insurance_type  TEXT,
    created_at      TIMESTAMP,
    _ingested_at    TIMESTAMP DEFAULT NOW()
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
    df["date_of_birth"] = pd.to_datetime(df["date_of_birth"])
    df["created_at"]    = pd.to_datetime(df["created_at"])

    conn = get_conn()
    with conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE)
            log.info("Table raw.patients ready")

            rows = [tuple(row) for row in df.itertuples(index=False)]
            execute_values(
                cur,
                """
                INSERT INTO raw.patients (
                    patient_id, first_name, last_name, date_of_birth, age,
                    gender, ethnicity, blood_type, state, zip_code,
                    insurance_type, created_at
                )
                VALUES %s
                ON CONFLICT (patient_id) DO UPDATE SET
                    age          = EXCLUDED.age,
                    _ingested_at = NOW()
                """,
                rows,
            )
            log.info("Upserted %d patient rows", len(rows))
    conn.close()
    log.info("✅ Patients ingestion complete")


if __name__ == "__main__":
    ingest()
