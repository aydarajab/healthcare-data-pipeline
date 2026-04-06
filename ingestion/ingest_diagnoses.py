"""
ingest_diagnoses.py
Loads diagnoses.csv into the raw.diagnoses PostgreSQL table.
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

RAW_FILE = Path(__file__).parent.parent / "data" / "raw" / "diagnoses.csv"

CREATE_TABLE = """
CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.diagnoses (
    diagnosis_id    TEXT PRIMARY KEY,
    encounter_id    TEXT,
    patient_id      TEXT,
    icd10_code      TEXT,
    description     TEXT,
    category        TEXT,
    diagnosis_rank  INTEGER,
    severity        TEXT,
    chronic_flag    BOOLEAN,
    resolved_flag   BOOLEAN,
    diagnosed_date  DATE,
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
    df["diagnosed_date"] = pd.to_datetime(df["diagnosed_date"], errors="coerce")
    df["created_at"]     = pd.to_datetime(df["created_at"],     errors="coerce")

    conn = get_conn()
    with conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE)
            log.info("Table raw.diagnoses ready")

            rows = [tuple(row) for row in df.itertuples(index=False)]
            execute_values(
                cur,
                """
                INSERT INTO raw.diagnoses (
                    diagnosis_id, encounter_id, patient_id, icd10_code,
                    description, category, diagnosis_rank, severity,
                    chronic_flag, resolved_flag, diagnosed_date, created_at
                )
                VALUES %s
                ON CONFLICT (diagnosis_id) DO UPDATE SET
                    _ingested_at = NOW()
                """,
                rows,
            )
            log.info("Upserted %d diagnosis rows", len(rows))
    conn.close()
    log.info("✅ Diagnoses ingestion complete")


if __name__ == "__main__":
    ingest()
