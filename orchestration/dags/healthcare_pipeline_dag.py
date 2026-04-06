"""
healthcare_pipeline_dag.py
Apache Airflow DAG — orchestrates the full healthcare data pipeline.
"""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

# ── Default args ─────────────────────────────────────────────────────────────
default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "email_on_failure": True,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

PROJECT_DIR = "/opt/airflow/dags/../healthcare-data-pipeline"
DBT_DIR     = f"{PROJECT_DIR}/dbt_project"

with DAG(
    dag_id="healthcare_data_pipeline",
    description="End-to-end healthcare ETL: ingest → dbt transform → test",
    default_args=default_args,
    schedule_interval="0 6 * * *",   # Daily at 6 AM
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["healthcare", "etl", "dbt"],
) as dag:

    # ── Step 1: Generate / refresh synthetic source data ─────────────────────
    generate_data = BashOperator(
        task_id="generate_synthetic_data",
        bash_command=f"cd {PROJECT_DIR} && python ingestion/generate_data.py",
    )

    # ── Step 2: Ingest raw tables ─────────────────────────────────────────────
    ingest_patients = BashOperator(
        task_id="ingest_patients",
        bash_command=f"cd {PROJECT_DIR} && python ingestion/ingest_patients.py",
    )

    ingest_encounters = BashOperator(
        task_id="ingest_encounters",
        bash_command=f"cd {PROJECT_DIR} && python ingestion/ingest_encounters.py",
    )

    ingest_diagnoses = BashOperator(
        task_id="ingest_diagnoses",
        bash_command=f"cd {PROJECT_DIR} && python ingestion/ingest_diagnoses.py",
    )

    # ── Step 3: dbt run (staging → marts) ────────────────────────────────────
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {DBT_DIR} && dbt run --profiles-dir . --target prod",
    )

    # ── Step 4: dbt test ──────────────────────────────────────────────────────
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {DBT_DIR} && dbt test --profiles-dir . --target prod",
    )

    # ── Step 5: Generate dbt docs ─────────────────────────────────────────────
    dbt_docs = BashOperator(
        task_id="dbt_generate_docs",
        bash_command=f"cd {DBT_DIR} && dbt docs generate --profiles-dir . --target prod",
    )

    # ── DAG Dependencies ──────────────────────────────────────────────────────
    (
        generate_data
        >> [ingest_patients, ingest_encounters, ingest_diagnoses]
        >> dbt_run
        >> dbt_test
        >> dbt_docs
    )
