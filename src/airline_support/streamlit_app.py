#!/usr/bin/env python3
"""Minimal Streamlit UI for the airline customer support assistant."""

from __future__ import annotations

import json
import urllib.request
from urllib.error import HTTPError, URLError

import streamlit as st

DEFAULT_BACKEND_URL = "http://127.0.0.1:8000"


def call_backend(query: str, backend_url: str) -> str:
    payload = json.dumps({"query": query}).encode("utf-8")
    request = urllib.request.Request(
        f"{backend_url.rstrip('/')}/support",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8")
            data = json.loads(body)
            return data.get("answer", "No answer returned from backend.")
    except HTTPError as exc:
        return f"Backend HTTP error: {exc.code} {exc.reason}"
    except URLError as exc:
        return f"Backend connection error: {exc.reason}"
    except Exception as exc:  # pragma: no cover - runtime-dependent
        return f"Unexpected error: {exc}"


def main() -> None:
    st.set_page_config(
        page_title="Airline Support Assistant",
        layout="centered",
    )

    st.title("Airline Customer Support Assistant")
    st.caption("Powered by FastAPI backend and Streamlit frontend.")

    backend_url = st.sidebar.text_input("Backend URL", DEFAULT_BACKEND_URL)
    st.sidebar.markdown(
        "Use the FastAPI backend endpoint at `/support` to process queries."
    )

    with st.form(key="support_form"):
        query = st.text_area("Enter your airline support question", height=160)
        submit = st.form_submit_button("Submit")

    if submit and query.strip():
        st.info("Sending query to backend...")
        answer = call_backend(query.strip(), backend_url)
        st.success("Response received")
        st.markdown("**Query**")
        st.write(query)
        st.markdown("**Assistant Response**")
        st.code(answer)
    elif submit:
        st.warning("Please enter a query before submitting.")

    st.markdown("---")
    st.markdown(
        "This app sends your request to the FastAPI backend at `/support` and displays the returned response." 
        "For local use, the default backend URL is `http://127.0.0.1:8000`."
    )


if __name__ == "__main__":
    main()
