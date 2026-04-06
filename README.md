# 🏥 Healthcare Data Pipeline

A production-style, end-to-end healthcare data engineering project built with **Python**, **dbt**, and **PostgreSQL**. This pipeline ingests synthetic patient data (FHIR-inspired), transforms it through layered dbt models, and surfaces insights via a reporting layer.

> ⚠️ All data in this project is **fully synthetic** and generated for demonstration purposes only. No real patient data is used.

---

## 📐 Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                      Data Sources (Synthetic)                  │
│     patients.csv  │  encounters.csv  │  diagnoses.csv          │
└───────────────────────────┬────────────────────────────────────┘
                            │  Python Ingestion Layer
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                    Raw Layer (PostgreSQL)                        │
│    raw.patients  │  raw.encounters  │  raw.diagnoses            │
└───────────────────────────┬────────────────────────────────────┘
                            │  dbt (Staging)
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                  Staging Layer (Cleaned / Typed)                │
│  stg_patients  │  stg_encounters  │  stg_diagnoses             │
└───────────────────────────┬────────────────────────────────────┘
                            │  dbt (Intermediate + Marts)
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                    Marts Layer (Business Logic)                 │
│  dim_patients  │  fct_encounters  │  patient_risk_summary      │
└───────────────────────────┬────────────────────────────────────┘
                            │
                            ▼
                  📊 Reporting / Dashboard Ready
```

---

## 🛠️ Tech Stack

| Layer         | Tool                        |
|---------------|-----------------------------|
| Ingestion     | Python 3.11, pandas, psycopg2 |
| Storage       | PostgreSQL 15               |
| Transformation | dbt-core + dbt-postgres    |
| Orchestration | Apache Airflow (optional)   |
| Testing       | dbt tests + Great Expectations |
| CI/CD         | GitHub Actions              |
| Containerization | Docker + Docker Compose  |

---

## 📁 Project Structure

```
healthcare-data-pipeline/
├── data/
│   ├── raw/                    # Raw CSV source files (synthetic)
│   ├── processed/              # Post-ingestion snapshots
│   └── seeds/                  # dbt seed files (reference/lookup data)
├── ingestion/
│   ├── generate_data.py        # Synthetic data generator
│   ├── ingest_patients.py      # Load patients → raw schema
│   ├── ingest_encounters.py    # Load encounters → raw schema
│   └── ingest_diagnoses.py     # Load diagnoses → raw schema
├── dbt_project/
│   ├── models/
│   │   ├── staging/            # stg_* models — clean & rename
│   │   ├── intermediate/       # int_* models — joins & enrichment
│   │   └── marts/              # dim_* / fct_* — analytics-ready
│   ├── tests/                  # Custom dbt tests
│   ├── macros/                 # Reusable Jinja macros
│   └── seeds/                  # Static lookup tables
├── orchestration/
│   └── dags/
│       └── healthcare_pipeline_dag.py
├── dashboards/
│   └── patient_summary_queries.sql
├── scripts/
│   ├── setup_db.py             # Initialize schemas & roles
│   └── run_pipeline.sh         # One-shot pipeline runner
├── .github/
│   └── workflows/
│       └── dbt_ci.yml          # GitHub Actions CI
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & setup environment

```bash
git clone https://github.com/YOUR_USERNAME/healthcare-data-pipeline.git
cd healthcare-data-pipeline

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start PostgreSQL via Docker

```bash
docker-compose up -d
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 4. Run the full pipeline

```bash
bash scripts/run_pipeline.sh
```

This will:
- Generate synthetic patient data
- Create raw schema tables
- Ingest CSVs into PostgreSQL
- Run all dbt models (staging → intermediate → marts)
- Execute dbt tests

---

## 📊 Key Data Models

### `dim_patients`
One row per patient with demographics, risk tier, and age bucket.

### `fct_encounters`
One row per clinical encounter with duration, type, cost, and patient linkage.

### `patient_risk_summary`
Aggregated mart showing encounter frequency, diagnosis count, and computed risk score per patient — ideal for downstream dashboards or ML feature engineering.

---

## 🧪 Data Quality Tests

dbt tests cover:
- `not_null` on all primary keys
- `unique` on patient IDs and encounter IDs
- `accepted_values` for gender, encounter type, and diagnosis severity
- Custom test: `assert_no_future_encounter_dates`

---

## 🔄 CI/CD

On every pull request, GitHub Actions will:
1. Spin up a test PostgreSQL instance
2. Run `dbt compile` and `dbt test`
3. Validate schema changes

---

## 📌 Future Enhancements

- [ ] Add real-time FHIR event streaming with Kafka
- [ ] Integrate Great Expectations for deeper data quality
- [ ] Connect to a BI tool (Metabase / Superset)
- [ ] Add dbt docs site via GitHub Pages
- [ ] Migrate to Snowflake or BigQuery

---

## 👤 Author

Built as a portfolio project demonstrating healthcare data engineering patterns.
