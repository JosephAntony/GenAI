#!/usr/bin/env python3
"""Database helpers for the airline assistant."""

from __future__ import annotations

import os
from typing import Any

import psycopg2

from .config import get_env


def get_connection_kwargs() -> dict[str, Any]:
    return {
        "host": get_env("POSTGRES_HOST") or "aws-1-ap-southeast-1.pooler.supabase.com",
        "port": int(get_env("POSTGRES_PORT") or "5432"),
        "dbname": get_env("POSTGRES_DB") or "postgres",
        "user": get_env("POSTGRES_USER"),
        "password": get_env("POSTGRES_PASSWORD"),
        "sslmode": "require",
    }


def test_connection() -> tuple[bool, str]:
    if not get_env("POSTGRES_USER") or not get_env("POSTGRES_PASSWORD"):
        return False, "POSTGRES_USER or POSTGRES_PASSWORD is missing"

    try:
        with psycopg2.connect(**get_connection_kwargs()) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user;")
                db_name, db_user = cur.fetchone()
        return True, f"connected to {db_name} as {db_user}"
    except Exception as exc:  # pragma: no cover - runtime-dependent
        return False, str(exc)
