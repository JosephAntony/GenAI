#!/usr/bin/env python3
"""RAG helper for airline policy questions using Pinecone and a PDF fallback."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import List, Optional

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover - optional dependency guard
    fitz = None

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency guard
    load_dotenv = None

try:
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:  # pragma: no cover - optional dependency guard
    Document = None
    RecursiveCharacterTextSplitter = None

_PINECONE_POPULATED = False


def _pdf_path() -> Path:
    return Path(__file__).resolve().parent / "Knowledge_Base_for_Airline_Info_and_FAQs (3).pdf"


def _load_environment() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if load_dotenv is not None and env_path.exists():
        load_dotenv(env_path, override=False)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _extract_text_from_pdf() -> str:
    if fitz is None:
        return ""

    pdf_path = _pdf_path()
    if not pdf_path.exists():
        return ""

    try:
        doc = fitz.open(str(pdf_path))
    except Exception:
        return ""

    pages = [page.get_text() for page in doc if page.get_text()]
    return "\n\n".join(pages)


def _extract_section(text: str, heading: str) -> str:
    pattern = re.compile(rf"(?im)^\s*(?:\d+\.\s+)?{re.escape(heading)}\b")
    match = pattern.search(text)
    if not match:
        return ""

    start = match.end()
    remainder = text[start:]
    next_heading = re.search(r"(?im)^\s*\d+\.\s+[A-Z]", remainder)
    if next_heading:
        remainder = remainder[: next_heading.start()]
    return _normalize(remainder)


def _get_embeddings():
    _load_environment()
    if not os.getenv("OPENAI_API_KEY"):
        return None
    try:
        from langchain_openai import OpenAIEmbeddings
    except Exception:
        return None
    return OpenAIEmbeddings(model="text-embedding-3-small")


def _get_pinecone_vector_store():
    _load_environment()
    api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "airline-faq-index")
    if not api_key or not index_name:
        return None

    try:
        from langchain_pinecone import PineconeVectorStore
        from pinecone import Pinecone
        from pinecone import ServerlessSpec
    except Exception:
        return None

    try:
        pc = Pinecone(api_key=api_key)
        existing_indexes = [item.name for item in pc.list_indexes()]
        if index_name not in existing_indexes:
            pc.create_index(
                name=index_name,
                dimension=1536,
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1"),
            )
        embeddings = _get_embeddings()
        if embeddings is None:
            return None
        return PineconeVectorStore(index_name=index_name, embedding=embeddings, pinecone_api_key=api_key)
    except Exception:
        return None


def _populate_pinecone_if_needed() -> bool:
    global _PINECONE_POPULATED
    if _PINECONE_POPULATED:
        return True

    _load_environment()
    api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "airline-faq-index")
    if not api_key or not index_name:
        return False

    if Document is None or RecursiveCharacterTextSplitter is None:
        return False

    pdf_text = _extract_text_from_pdf()
    if not pdf_text:
        return False

    chunks = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120).split_text(pdf_text)
    docs = [Document(page_content=chunk, metadata={"source": "airline_faq_pdf"}) for chunk in chunks]

    try:
        from langchain_openai import OpenAIEmbeddings
        from langchain_pinecone import PineconeVectorStore
    except Exception:
        return False

    try:
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        PineconeVectorStore.from_documents(
            documents=docs,
            embedding=embeddings,
            index_name=index_name,
            pinecone_api_key=api_key,
        )
        _PINECONE_POPULATED = True
        return True
    except Exception:
        return False


def _try_pinecone(query: str, limit: int) -> List[str]:
    """Try Pinecone vector retrieval when the environment is configured."""
    if not query or not query.strip():
        return []

    try:
        vector_store = _get_pinecone_vector_store()
        if vector_store is None:
            return []
        docs = vector_store.similarity_search(query, k=limit)
        matches = [
            _normalize(doc.page_content[:1200])
            for doc in docs
            if getattr(doc, "page_content", "")
        ]
        if matches:
            return matches
    except Exception:
        pass

    if _populate_pinecone_if_needed():
        try:
            vector_store = _get_pinecone_vector_store()
            if vector_store is None:
                return []
            docs = vector_store.similarity_search(query, k=limit)
            return [
                _normalize(doc.page_content[:1200])
                for doc in docs
                if getattr(doc, "page_content", "")
            ]
        except Exception:
            return []
    return []


def summarize_policy_answer(query: str, snippets: List[str]) -> str:
    """Turn retrieved policy snippets into a short, direct answer."""
    if not snippets:
        return "I could not find a policy answer in the knowledge base."

    text = " ".join(snippets)
    lower_text = text.lower()

    if "cabin baggage" in lower_text and "checked baggage" in lower_text:
        cabin_match = re.search(r"cabin baggage[^.]*?(\d+\s+piece up to\s+\d+\s+kg[^.]+)", text, re.I)
        checked_match = re.search(r"checked baggage[^.]*?(economy:\s*\d+\s+kg[^.]+)", text, re.I)
        parts = []
        if cabin_match:
            parts.append(f"Cabin baggage: {cabin_match.group(1).strip()}")
        if checked_match:
            parts.append(f"Checked baggage: {checked_match.group(1).strip()}")
        if parts:
            return " ".join(parts)

    if "economy" in lower_text and "kg" in lower_text:
        economy_match = re.search(r"economy:\s*(\d+\s+kg[^.]+)", text, re.I)
        if economy_match:
            return f"Economy checked baggage: {economy_match.group(1).strip()}"

    return " ".join(snippets[:2]).strip()


def get_knowledge_snippets(query: str, limit: int = 3) -> List[str]:
    """Return concise, relevant snippets from Pinecone or the local PDF fallback."""
    if not query or not query.strip():
        return []

    pinecone_matches = _try_pinecone(query, limit)
    if pinecone_matches:
        return pinecone_matches

    pdf_text = _extract_text_from_pdf()
    if not pdf_text:
        return []

    q = query.lower()
    if any(keyword in q for keyword in ["baggage", "checked", "cabin", "wheelchair", "pet", "policy"]):
        section = _extract_section(pdf_text, "Baggage Policy")
        if section:
            lines = [line.strip() for line in section.splitlines() if line.strip()]
            relevant_lines = [
                line
                for line in lines
                if any(token in line.lower() for token in ["free", "cabin", "checked", "economy", "kg", "allowed", "restricted", "lost", "delayed"])
            ]
            if relevant_lines:
                return relevant_lines[:limit]

    sentences = re.split(r"(?<=[.!?])\s+", pdf_text)
    scored: List[tuple[int, str]] = []
    for sentence in sentences:
        lower_sentence = sentence.lower()
        score = 0
        if "baggage" in lower_sentence:
            score += 3
        if any(word in lower_sentence for word in ["checked", "cabin", "economy", "free", "kg", "refund", "cancellation", "policy"]):
            score += 2
        if any(keyword in q for keyword in ["baggage", "refund", "cancellation", "policy", "wheelchair", "pet", "checked", "cabin"]):
            score += 2
        if any(word in q for word in ["domestic", "international"]) and any(word in lower_sentence for word in ["domestic", "international"]):
            score += 1
        if score >= 4:
            scored.append((score, sentence.strip()))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [snippet for _, snippet in scored[:limit] if snippet]
