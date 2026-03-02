from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

import os

from dotenv import load_dotenv


load_dotenv()

EmbeddingBackend = Literal["ollama", "openai"]


@dataclass
class OllamaEmbeddingSettings:
    """Settings for Ollama embedding backend."""

    base_url: str = "http://localhost:11434"
    model: str = "nomic-embed-text"


@dataclass
class LLMSettings:
    """Configuration for the LLM (chat) backend."""

    api_key: str
    model: str = "gpt-4.1-mini"
    temperature: float = 0.2
    embedding_model: str = "text-embedding-3-small"


def get_embedding_backend() -> EmbeddingBackend:
    """Return the embedding backend: 'ollama' or 'openai'."""
    raw = (os.getenv("EMBEDDING_BACKEND") or "ollama").strip().lower()
    if raw in ("ollama", "openai"):
        return raw
    return "ollama"


def get_ollama_embedding_settings() -> OllamaEmbeddingSettings:
    """Load Ollama embedding settings from environment."""
    return OllamaEmbeddingSettings(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        model=os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"),
    )


def get_llm_settings() -> LLMSettings:
    """Load LLM (chat) settings from environment variables."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. "
            "Export it in your shell or define it in a .env file."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

    temperature_str: Optional[str] = os.getenv("OPENAI_TEMPERATURE")
    if temperature_str is not None:
        try:
            temperature = float(temperature_str)
        except ValueError:
            raise RuntimeError("OPENAI_TEMPERATURE must be a valid float.")
    else:
        temperature = 0.2

    return LLMSettings(
        api_key=api_key,
        model=model,
        temperature=temperature,
        embedding_model=embedding_model,
    )


__all__ = [
    "EmbeddingBackend",
    "LLMSettings",
    "OllamaEmbeddingSettings",
    "get_embedding_backend",
    "get_llm_settings",
    "get_ollama_embedding_settings",
]
