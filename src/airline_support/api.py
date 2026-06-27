#!/usr/bin/env python3
"""FastAPI backend for the airline customer support assistant."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from .chat import run_chat

app = FastAPI(
    title="Airline Customer Support API",
    description="API interface for the airline assistant described in the notebook.",
    version="1.0.0",
)


class QueryRequest(BaseModel):
    query: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "message": "Airline assistant API is running."}


@app.post("/support")
def support(payload: QueryRequest) -> dict[str, str]:
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    answer = run_chat(payload.query)
    return {"query": payload.query, "answer": answer}


@app.get("/support")
def support_get(query: str = Query(..., min_length=1)) -> dict[str, str]:
    answer = run_chat(query)
    return {"query": query, "answer": answer}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("airline_support.api:app", host="0.0.0.0", port=8000, reload=True)
