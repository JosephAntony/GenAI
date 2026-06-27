# GenAI

## Airline assistant

This project now includes a lightweight airline support assistant with:
- input guardrails for unsafe or prompt-injection style requests
- query routing between flight-data and policy-based requests
- SQL validation for read-only flight lookups
- a simple CLI chat loop for interactive use

### Run the assistant

```bash
cd /workspaces/GenAI
/usr/local/bin/python -m src.airline_support.app "Show me flights from Delhi to Nagpur"
```

To start the interactive chat loop:

```bash
cd /workspaces/GenAI
/usr/local/bin/python -m src.airline_support.app chat
```

## Docker and Hugging Face Spaces

Build the Docker image locally:

```bash
docker build -t genai-airline .
```

Run the container locally:

```bash
docker run -p 8501:8501 -p 8000:8000 genai-airline
```

Then open:
- `http://127.0.0.1:8501` for the Streamlit frontend
- `http://127.0.0.1:8000/health` for the FastAPI health check
- `http://127.0.0.1:8000/docs` for FastAPI Swagger UI

### Hugging Face Spaces

This repository is configured for Hugging Face Spaces using the Streamlit app as the public interface.

- The container uses `startup.sh` to launch FastAPI on port `8000` and Streamlit on `PORT` (or `8501` by default).
- If Spaces sets a `PORT` environment variable, Streamlit will listen on that port automatically.

To use this project on Hugging Face Spaces, include `Dockerfile`, `.dockerignore`, and `startup.sh` in the repo root. Spaces will start the app via `startup.sh` and expose the Streamlit UI.
