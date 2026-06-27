#!/usr/bin/env python3
"""CLI chat entry point for the airline assistant."""

from __future__ import annotations

from .assistant import build_assistant_response
from .db import test_connection


def run_chat(query: str) -> str:
    connected, detail = test_connection()
    db_result = None
    if connected:
        db_result = detail
    return build_assistant_response(query, db_result)


def run_cli_chat() -> None:
    """Run a lightweight interactive chat loop in the terminal."""
    print("Airline assistant chat")
    print("Type 'exit' to quit.")
    while True:
        try:
            query = input("You: ").strip()
        except EOFError:
            break
        if not query:
            continue
        if query.lower() in {"exit", "quit"}:
            break
        print(run_chat(query))
        print()
