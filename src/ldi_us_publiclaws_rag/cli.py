from __future__ import annotations

import textwrap
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel

from . import __version__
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


if __name__ == "__main__":
    app()
