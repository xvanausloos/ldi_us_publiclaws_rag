"""Minimal FastAPI app for production deployment (Docker/K8s)."""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import __version__
from .database import get_session, init_db
from .ingest import ingest_laws
from .llm import chat as llm_chat

app = FastAPI(
    title="LDI US Public Laws RAG",
    version=__version__,
    description="LLM-powered RAG for U.S. public laws.",
)


class ChatRequest(BaseModel):
    prompt: str
    system: Optional[str] = None


class ChatResponse(BaseModel):
    response: str


class IngestRequest(BaseModel):
    tenant_id: str = "default"
    collection_name: str = "laws"
    query: str = "climate change"
    page_size: int = 5
    api_key: str = "DEMO_KEY"


class IngestResponse(BaseModel):
    ingested: int


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    try:
        response = llm_chat(req.prompt, system=req.system)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/documents")
async def list_documents(
    tenant_id: Optional[str] = None,
    collection: Optional[str] = None,
    limit: int = 50,
) -> dict:
    from sqlalchemy import text

    await init_db()
    async with get_session() as db:
        q = "SELECT id, tenant_id, collection_name, content FROM documents WHERE 1=1"
        params: dict = {"limit": limit}
        if tenant_id is not None:
            q += " AND tenant_id = :tenant_id"
            params["tenant_id"] = tenant_id
        if collection is not None:
            q += " AND collection_name = :collection_name"
            params["collection_name"] = collection
        q += " ORDER BY id LIMIT :limit"
        result = await db.execute(text(q), params)
        rows = result.fetchall()
    return {
        "count": len(rows),
        "documents": [
            {
                "id": r[0],
                "tenant_id": r[1],
                "collection_name": r[2],
                "content_preview": (r[3] or "")[:200],
            }
            for r in rows
        ],
    }


@app.post("/ingest", response_model=IngestResponse)
async def ingest(req: IngestRequest) -> IngestResponse:
    try:
        count = await ingest_laws(
            req.tenant_id,
            req.collection_name,
            query=req.query,
            page_size=req.page_size,
            api_key=req.api_key,
        )
        return IngestResponse(ingested=count)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
