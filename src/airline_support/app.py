#!/usr/bin/env python3
"""Simple CLI app for the airline assistant."""

from __future__ import annotations

import sys
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

try:
    from airline_support.chat import run_chat, run_cli_chat
except ModuleNotFoundError:  # pragma: no cover - allows running as a script from this directory
    from chat import run_chat, run_cli_chat


def main() -> int:
    query = " ".join(sys.argv[1:]).strip()
    if not query:
        query = input("Enter your airline support query: ").strip()

    if query.lower() in {"chat", "interactive"}:
        run_cli_chat()
        return 0

    print("Airline assistant app")
    print("=" * 24)
    print(run_chat(query))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
