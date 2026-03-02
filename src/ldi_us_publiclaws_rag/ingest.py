"""Async ingestion of U.S. public laws from GovInfo (open data)."""

from __future__ import annotations

import uuid
from typing import Any

import httpx
from sqlalchemy import text

from .database import get_session, init_db
from .embedding import embed_text

GOVINFO_SEARCH_URL = "https://api.govinfo.gov/search"


async def fetch_laws(
    query: str = "climate change",
    page_size: int = 5,
    api_key: str = "DEMO_KEY",
) -> dict[str, Any]:
    """Fetch law metadata from GovInfo search API (POST with JSON body)."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            GOVINFO_SEARCH_URL,
            params={"api_key": api_key},
            json={
                "query": query,
                "pageSize": str(page_size),
                "offsetMark": "*",
                "sorts": [{"field": "score", "sortOrder": "DESC"}],
            },
        )
        response.raise_for_status()
        return response.json()


async def ingest_laws(
    tenant_id: str,
    collection_name: str,
    query: str = "climate change",
    page_size: int = 5,
    api_key: str = "DEMO_KEY",
) -> int:
    """
    Fetch laws from GovInfo and ingest into the documents table with embeddings.

    Returns the number of documents inserted.
    """
    await init_db()

    laws = await fetch_laws(query=query, page_size=page_size, api_key=api_key)
    results = laws.get("results") or []
    count = 0

    async with get_session() as db:
        for item in results:
            content = (item.get("title") or "") + "\n" + (item.get("summary") or "")
            embedding = await embed_text(content)

            await db.execute(
                text("""
                INSERT INTO documents (
                    id, tenant_id, collection_name,
                    content, metadata, embedding
                )
                VALUES (
                    :id, :tenant_id, :collection_name,
                    :content, :metadata, :embedding
                )
                """),
                {
                    "id": str(uuid.uuid4()),
                    "tenant_id": tenant_id,
                    "collection_name": collection_name,
                    "content": content,
                    "metadata": '{"source": "govinfo"}',
                    "embedding": embedding,
                },
            )
            count += 1

    return count


__all__ = ["fetch_laws", "ingest_laws"]
