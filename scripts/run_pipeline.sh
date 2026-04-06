#!/usr/bin/env bash
# run_pipeline.sh — Full end-to-end pipeline runner for local development.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DBT_DIR="$PROJECT_DIR/dbt_project"

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   🏥  Healthcare Data Pipeline               ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# ── 1. Generate synthetic data ───────────────────────────────────────────────
echo "▶ Step 1/5 — Generating synthetic data..."
python "$PROJECT_DIR/ingestion/generate_data.py"

# ── 2. Ingest raw tables ─────────────────────────────────────────────────────
echo ""
echo "▶ Step 2/5 — Ingesting raw tables into PostgreSQL..."
python "$PROJECT_DIR/ingestion/ingest_patients.py"
python "$PROJECT_DIR/ingestion/ingest_encounters.py"
python "$PROJECT_DIR/ingestion/ingest_diagnoses.py"

# ── 3. dbt run ───────────────────────────────────────────────────────────────
echo ""
echo "▶ Step 3/5 — Running dbt models (staging → intermediate → marts)..."
cd "$DBT_DIR"
dbt run --profiles-dir . --target dev

# ── 4. dbt test ──────────────────────────────────────────────────────────────
echo ""
echo "▶ Step 4/5 — Running dbt tests..."
dbt test --profiles-dir . --target dev

# ── 5. dbt docs ──────────────────────────────────────────────────────────────
echo ""
echo "▶ Step 5/5 — Generating dbt documentation..."
dbt docs generate --profiles-dir . --target dev

echo ""
echo "✅  Pipeline complete! Run 'dbt docs serve' inside dbt_project/ to view docs."
echo ""
