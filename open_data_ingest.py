import httpx
import asyncio
import uuid
from sqlalchemy import text
from app.database import AsyncSessionLocal
from app.embedding import embed_text

GOVINFO_BASE = "https://www.govinfo.gov/wssearch/rb"

async def fetch_laws(query="climate change", page_size=5):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://api.govinfo.gov/search",
            params={
                "query": query,
                "pageSize": page_size,
                "api_key": "DEMO_KEY"
            }
        )

        return response.json()

async def ingest_laws(tenant_id, collection_name):

    laws = await fetch_laws()

    async with AsyncSessionLocal() as db:

        for item in laws["results"]:
            content = item.get("title", "") + "\n" + item.get("summary", "")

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
                    "metadata": {"source": "govinfo"},
                    "embedding": embedding
                }
            )

        await db.commit()