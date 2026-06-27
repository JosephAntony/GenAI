#!/usr/bin/env python3
"""Simple airline assistant pipeline entry point."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from airline_support.chat import run_chat
from airline_support.config import get_env
from airline_support.db import test_connection


def _env_status(names: Iterable[str]) -> list[str]:
    return [f"{name}={'set' if get_env(name) else 'missing'}" for name in names]


def main() -> int:
    print("Airline assistant pipeline")
    print("=" * 28)
    print("Current environment status:")
    for item in _env_status([
        "OPENAI_API_KEY",
        "PINECONE_API_KEY",
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    ]):
        print(f"- {item}")

    connected, detail = test_connection()
    if connected:
        print(f"Database check: {detail}")
    else:
        print(f"Database check failed: {detail}")

    response = run_chat("Hello, I need airline support")
    print("Assistant response:")
    print(response)

    print("Pipeline initialization complete.")
    return 0 if connected else 0


if __name__ == "__main__":
    raise SystemExit(main())
