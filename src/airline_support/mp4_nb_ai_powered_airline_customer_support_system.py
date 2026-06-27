#!/usr/bin/env python3
"""Runnable version of the notebook-based airline support entry point."""

from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    import psycopg2
except ImportError:  # pragma: no cover - optional dependency guard
    psycopg2 = None

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def get_env(name: str, default: str | None = None) -> str | None:
    return os.getenv(name, default)


def main() -> int:
    print("Airline customer support workflow starter")
    print("=" * 42)
    print("Environment variables loaded from .env")
    print("- OPENAI_API_KEY:", "set" if get_env("OPENAI_API_KEY") else "missing")
    print("- PINECONE_API_KEY:", "set" if get_env("PINECONE_API_KEY") else "missing")
    print("- POSTGRES_HOST:", get_env("POSTGRES_HOST", "aws-1-ap-southeast-1.pooler.supabase.com"))
    print("- POSTGRES_PORT:", get_env("POSTGRES_PORT", "5432"))
    print("- POSTGRES_DB:", get_env("POSTGRES_DB", "postgres"))
    print("- POSTGRES_USER:", get_env("POSTGRES_USER"))
    print("- POSTGRES_PASSWORD:", "set" if get_env("POSTGRES_PASSWORD") else "missing")

    if psycopg2 is None:
        print("psycopg2 is not installed")
        return 0

    host = get_env("POSTGRES_HOST") or "aws-1-ap-southeast-1.pooler.supabase.com"
    port = int(get_env("POSTGRES_PORT") or "5432")
    dbname = get_env("POSTGRES_DB") or "postgres"
    user = get_env("POSTGRES_USER")
    password = get_env("POSTGRES_PASSWORD")

    if not user or not password:
        print("Database credentials are incomplete")
        return 0

    try:
        with psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password, sslmode="require") as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user;")
                db_name, db_user = cur.fetchone()
        print(f"Supabase connection check: connected to {db_name} as {db_user}")
    except Exception as exc:
        print(f"Supabase connection check failed: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
