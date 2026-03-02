from __future__ import annotations

from typing import Iterable, List, Mapping, Optional

from openai import OpenAI

from .config import get_llm_settings


def _build_messages(
    user_prompt: str,
    system_prompt: Optional[str] = None,
    context_chunks: Optional[Iterable[str]] = None,
) -> List[Mapping[str, str]]:
    messages: List[Mapping[str, str]] = []

    if system_prompt:
        messages.append({"role": "developer", "content": system_prompt})

    if context_chunks:
        context_text = "\n\n".join(context_chunks)
        messages.append(
            {
                "role": "system",
                "content": (
                    "You are a legal assistant specializing in U.S. public laws. "
                    "Use the following context snippets when relevant, but be honest "
                    "when the context is insufficient.\n\n"
                    f"Context:\n{context_text}"
                ),
            }
        )

    messages.append({"role": "user", "content": user_prompt})
    return messages


def chat(
    prompt: str,
    *,
    system: Optional[str] = None,
    context_chunks: Optional[Iterable[str]] = None,
) -> str:
    """
    Call the configured LLM with an optional system prompt and context.

    This is a thin wrapper around the OpenAI Chat Completions API to make it easy to
    swap out later for another provider or for a higher-level RAG pipeline.
    """
    settings = get_llm_settings()
    client = OpenAI(api_key=settings.api_key)

    messages = _build_messages(prompt, system_prompt=system, context_chunks=context_chunks)

    completion = client.chat.completions.create(
        model=settings.model,
        temperature=settings.temperature,
        messages=messages,
    )

    choice = completion.choices[0]
    content = choice.message.content
    return content or ""


__all__ = ["chat"]
