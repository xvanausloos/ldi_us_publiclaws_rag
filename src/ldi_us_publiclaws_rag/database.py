"""Async database session and documents table for RAG ingestion."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from dotenv import load_dotenv

load_dotenv()

# Default to SQLite in project data/ dir; override with DATABASE_URL (e.g. postgresql+asyncpg://...)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./data/ldi_rag.db",
)

engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv("SQL_ECHO", "").lower() in ("1", "true", "yes"),
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def init_db() -> None:
    """Create documents table if it does not exist. For SQLite, ensure parent dir exists."""
    if "sqlite" in DATABASE_URL:
        path = DATABASE_URL.replace("sqlite+aiosqlite:///", "").rstrip()
        if path.startswith("./") or not path.startswith("/"):
            import pathlib
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    async with engine.begin() as conn:
        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                collection_name TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT,
                embedding TEXT
            )
            """)
        )


@asynccontextmanager
async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield an async session for ingestion/query use."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


__all__ = ["AsyncSessionLocal", "get_session", "init_db", "engine"]
