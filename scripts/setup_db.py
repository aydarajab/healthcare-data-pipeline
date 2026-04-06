"""
setup_db.py
Creates the healthcare database, schemas, and a read-only reporting role.
Run this once before the first pipeline execution.
"""

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

load_dotenv()

HOST     = os.getenv("DB_HOST", "localhost")
PORT     = int(os.getenv("DB_PORT", 5432))
DBNAME   = os.getenv("DB_NAME", "healthcare")
USER     = os.getenv("DB_USER", "postgres")
PASSWORD = os.getenv("DB_PASSWORD", "postgres")


def create_database():
    conn = psycopg2.connect(host=HOST, port=PORT, dbname="postgres",
                            user=USER, password=PASSWORD)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    with conn.cursor() as cur:
        cur.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DBNAME}'")
        if not cur.fetchone():
            cur.execute(f"CREATE DATABASE {DBNAME}")
            print(f"  ✅ Database '{DBNAME}' created.")
        else:
            print(f"  ℹ️  Database '{DBNAME}' already exists.")
    conn.close()


def setup_schemas():
    conn = psycopg2.connect(host=HOST, port=PORT, dbname=DBNAME,
                            user=USER, password=PASSWORD)
    with conn:
        with conn.cursor() as cur:
            for schema in ("raw", "staging", "intermediate", "marts"):
                cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
                print(f"  ✅ Schema '{schema}' ready.")

            # Read-only reporting role
            cur.execute("""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT FROM pg_catalog.pg_roles WHERE rolname = 'reporting_ro'
                    ) THEN
                        CREATE ROLE reporting_ro LOGIN PASSWORD 'reporting_ro_pass';
                    END IF;
                END
                $$;
            """)
            cur.execute("GRANT USAGE ON SCHEMA marts TO reporting_ro")
            cur.execute("""
                GRANT SELECT ON ALL TABLES IN SCHEMA marts TO reporting_ro
            """)
            cur.execute("""
                ALTER DEFAULT PRIVILEGES IN SCHEMA marts
                GRANT SELECT ON TABLES TO reporting_ro
            """)
            print("  ✅ Role 'reporting_ro' configured.")
    conn.close()


if __name__ == "__main__":
    print("🔧 Setting up healthcare database...")
    create_database()
    setup_schemas()
    print("✅ Database setup complete.")
