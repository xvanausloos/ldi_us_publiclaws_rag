from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import os

from dotenv import load_dotenv


load_dotenv()


@dataclass
class LLMSettings:
    """Configuration for the LLM backend."""

    api_key: str
    # Sensible default; override with OPENAI_MODEL if needed.
    model: str = "gpt-4.1-mini"
    temperature: float = 0.2


def get_llm_settings() -> LLMSettings:
    """Load LLM settings from environment variables."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. "
            "Export it in your shell or define it in a .env file."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    temperature_str: Optional[str] = os.getenv("OPENAI_TEMPERATURE")
    if temperature_str is not None:
        try:
            temperature = float(temperature_str)
        except ValueError:
            raise RuntimeError("OPENAI_TEMPERATURE must be a valid float.")
    else:
        temperature = 0.2

    return LLMSettings(api_key=api_key, model=model, temperature=temperature)


__all__ = ["LLMSettings", "get_llm_settings"]
