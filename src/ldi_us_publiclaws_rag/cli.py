from __future__ import annotations

import os
import textwrap
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel

import asyncio

from rich.table import Table

from . import __version__
from .config import get_embedding_backend, get_ollama_embedding_settings
from .database import get_session, init_db
from .ingest import ingest_laws
from .llm import chat as llm_chat


app = typer.Typer(help="LLM-powered RAG toolkit for U.S. public laws.")
console = Console()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show version and exit.",
        is_eager=True,
    ),
) -> None:
    if version:
        console.print(f"ldi-us-publiclaws-rag v{__version__}")
        raise typer.Exit()


@app.command(name="chat", help="Send a one-off prompt to the configured LLM.")
def chat(
    prompt: str = typer.Argument(..., help="User prompt to send to the LLM."),
    system: Optional[str] = typer.Option(
        None,
        "--system",
        "-s",
        help="Optional system/developer instructions to steer the model.",
    ),
) -> None:
    console.print(Panel.fit("Sending prompt to LLM...", style="bold cyan"))

    try:
        response = llm_chat(prompt, system=system)
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]Error while calling LLM:[/bold red] {exc}")
        raise typer.Exit(code=1)

    wrapped = textwrap.fill(response, width=100)
    console.print(Panel(wrapped, title="LLM response", border_style="green"))


@app.command(name="embedding-info", help="Show which embedding backend and model are used for vectors.")
def embedding_info() -> None:
    """Print current embedding backend and model (for verifying Ollama vs OpenAI)."""
    backend = get_embedding_backend()
    if backend == "ollama":
        ollama = get_ollama_embedding_settings()
        console.print("Embedding backend: [bold green]Ollama[/bold green]")
        console.print(f"  Model: {ollama.model}")
        console.print(f"  Base URL: {ollama.base_url}")
    else:
        model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        console.print("Embedding backend: [bold blue]OpenAI[/bold blue]")
        console.print(f"  Model: {model}")


@app.command(name="list", help="List documents indexed in the RAG store.")
def list_docs(
    tenant_id: Optional[str] = typer.Option(None, "--tenant", "-t", help="Filter by tenant ID."),
    collection: Optional[str] = typer.Option(None, "--collection", "-c", help="Filter by collection name."),
    limit: int = typer.Option(50, "--limit", "-n", help="Maximum number of documents to show."),
) -> None:
    """Show id, tenant, collection, and a short content preview for each indexed document."""
    from sqlalchemy import text

    async def _list() -> list[tuple[str, str, str, str]]:
        await init_db()
        async with get_session() as db:
            q = "SELECT id, tenant_id, collection_name, content FROM documents WHERE 1=1"
            params: dict = {}
            if tenant_id is not None:
                q += " AND tenant_id = :tenant_id"
                params["tenant_id"] = tenant_id
            if collection is not None:
                q += " AND collection_name = :collection_name"
                params["collection_name"] = collection
            q += " ORDER BY id LIMIT :limit"
            params["limit"] = limit
            result = await db.execute(text(q), params)
            return [(str(r[0]), str(r[1]), str(r[2]), (r[3] or "")[:120]) for r in result.fetchall()]

    try:
        rows = asyncio.run(_list())
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]Error listing documents:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    if not rows:
        console.print("[dim]No documents in the index. Run [bold]laws-rag ingest[/bold] first.[/dim]")
        return

    table = Table(title="Indexed documents")
    table.add_column("ID", style="dim")
    table.add_column("Tenant", style="cyan")
    table.add_column("Collection", style="green")
    table.add_column("Content (preview)", max_width=60, overflow="fold")
    for id_, tenant, coll, content in rows:
        table.add_row(id_[:8] + "…" if len(id_) > 8 else id_, tenant, coll, content.strip() or "[empty]")
    console.print(table)
    console.print(f"[dim]Total shown: {len(rows)}[/dim]")


@app.command(name="ingest", help="Ingest U.S. public laws from GovInfo into the local DB with embeddings.")
def ingest(
    tenant_id: str = typer.Option("default", "--tenant", "-t", help="Tenant ID for the ingested documents."),
    collection: str = typer.Option("laws", "--collection", "-c", help="Collection name to store documents in."),
    query: str = typer.Option("climate change", "--query", "-q", help="GovInfo search query."),
    page_size: int = typer.Option(5, "--page-size", "-n", help="Number of results to fetch and ingest."),
    api_key: str = typer.Option("DEMO_KEY", "--api-key", help="GovInfo API key (use DEMO_KEY for testing)."),
) -> None:
    backend = get_embedding_backend()
    if backend == "ollama":
        ollama = get_ollama_embedding_settings()
        console.print(
            Panel.fit(
                f"Ingesting laws from GovInfo... [dim](embedding: [bold]Ollama[/bold] {ollama.model} @ {ollama.base_url})[/dim]",
                style="bold cyan",
            )
        )
    else:
        console.print(
            Panel.fit(
                "Ingesting laws from GovInfo... [dim](embedding: OpenAI)[/dim]",
                style="bold cyan",
            )
        )
    try:
        count = asyncio.run(ingest_laws(tenant_id, collection, query=query, page_size=page_size, api_key=api_key))
        console.print(f"[bold green]Ingested {count} document(s).[/bold green]")
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]Error during ingestion:[/bold red] {exc}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
