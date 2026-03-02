"""Text embeddings for RAG document indexing (Ollama or OpenAI)."""

from __future__ import annotations

import asyncio
import json
from typing import List

from .config import (
    get_embedding_backend,
    get_llm_settings,
    get_ollama_embedding_settings,
)


def _embed_openai_sync(text: str) -> str:
    from openai import OpenAI

    settings = get_llm_settings()
    client = OpenAI(api_key=settings.api_key)
    response = client.embeddings.create(
        input=text,
        model=settings.embedding_model,
    )
    vector: List[float] = response.data[0].embedding
    return json.dumps(vector)


def _embed_ollama_sync(text: str) -> str:
    from ollama import Client

    settings = get_ollama_embedding_settings()
    client = Client(host=settings.base_url)
    response = client.embed(model=settings.model, input=text)
    # response.embeddings is a list; single input -> one vector
    vector: List[float] = response.embeddings[0]
    return json.dumps(vector)


def _embed_sync(text: str) -> str:
    backend = get_embedding_backend()
    if backend == "ollama":
        return _embed_ollama_sync(text)
    return _embed_openai_sync(text)


async def embed_text(text: str) -> str:
    """
    Embed a single text and return its vector as a JSON string for storage.

    Uses the configured embedding backend (Ollama by default, or OpenAI).
    Runs the sync client in a thread so async ingestion is not blocked.
    """
    return await asyncio.to_thread(_embed_sync, text)


def embed_text_sync(text: str) -> str:
    """Synchronous wrapper for embed_text."""
    return _embed_sync(text)


__all__ = ["embed_text", "embed_text_sync"]
