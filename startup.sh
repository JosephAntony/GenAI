#!/usr/bin/env bash
set -e

# Start the FastAPI backend in the background.
uvicorn src.airline_support.api:app --host 0.0.0.0 --port 8000 &

# Use Hugging Face Spaces PORT if set, otherwise default to 8501.
PORT=${PORT:-8501}

# Start the Streamlit frontend in the foreground so the container stays alive.
exec streamlit run src/airline_support/streamlit_app.py --server.port "$PORT" --server.address 0.0.0.0
