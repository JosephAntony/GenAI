#!/usr/bin/env python3
"""Runnable entry point for the airline assistant workflow."""

from __future__ import annotations

import sys
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from airline_support.airline_assistant_pipeline import main as pipeline_main


if __name__ == "__main__":
    raise SystemExit(pipeline_main())
