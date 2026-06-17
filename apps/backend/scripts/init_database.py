#!/usr/bin/env python3
"""Apply canonical schema.sql and audit_logs migration to PostgreSQL."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg2

BACKEND_ROOT = Path(__file__).resolve().parents[1]
AUDIT = BACKEND_ROOT / "migrations" / "002_audit_logs.sql"


def schema_candidates() -> list[Path]:
    candidates = [BACKEND_ROOT / "database" / "schema.sql"]
    monorepo_schema = BACKEND_ROOT.parent.parent / "specs" / "database" / "schema.sql"
    candidates.append(monorepo_schema)
    return candidates


def resolve_schema_path() -> Path:
    for candidate in schema_candidates():
        if candidate.exists():
            return candidate
    checked = ", ".join(str(path) for path in schema_candidates())
    raise FileNotFoundError(f"Schema not found. Checked: {checked}")


def schema_is_applied(database_url: str) -> bool:
    with psycopg2.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT to_regclass('public.products')")
            if cur.fetchone()[0] is None:
                return False
            cur.execute("SELECT COUNT(*) FROM products")
            return cur.fetchone()[0] > 0


def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("DATABASE_URL is required", file=sys.stderr)
        sys.exit(1)

    schema = resolve_schema_path()

    if schema_is_applied(database_url):
        print("Schema already applied, skipping base schema.")
    else:
        sql = schema.read_text()
        print(f"Applying schema from {schema}...")
        with psycopg2.connect(database_url) as conn:
            conn.autocommit = False
            with conn.cursor() as cur:
                try:
                    cur.execute(sql)
                    conn.commit()
                except Exception:
                    conn.rollback()
                    raise
        print("Applied schema.")

    if not AUDIT.exists():
        print(f"Missing audit_logs file: {AUDIT}", file=sys.stderr)
        sys.exit(1)

    audit_sql = AUDIT.read_text()
    print(f"Applying audit_logs from {AUDIT}...")
    with psycopg2.connect(database_url) as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(audit_sql)
    print("Applied audit_logs.")

    print("Database initialization complete.")


if __name__ == "__main__":
    main()
