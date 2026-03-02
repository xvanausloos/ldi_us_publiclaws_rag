## LLM RAG scaffold (uv-based)

This repository is scaffolded as a modern Python LLM project using **uv** for dependency
management and a `src/` layout.

The example code is focused on building an LLM-backed RAG system for U.S. public laws, but the
structure is generic enough to adapt to other domains.

### Prerequisites

- **Python**: 3.10 or newer
- **uv**: see installation instructions at `https://docs.astral.sh/uv/getting-started/installation/`

- **LLM (chat)**: OpenAI is used by default; set `OPENAI_API_KEY` in your environment.
- **Embeddings**: **Ollama** is used by default for generating vectors (no API key). Install [Ollama](https://ollama.com), run it locally, and pull an embedding model: `ollama pull nomic-embed-text`. To use OpenAI for embeddings instead, set `EMBEDDING_BACKEND=openai`.

### Project layout

- `pyproject.toml` – project metadata, dependencies, and uv configuration
- `src/ldi_us_publiclaws_rag/` – main package
  - `cli.py` – Typer-based command-line interface (`chat`, `ingest`, `list`, `embedding-info`)
  - `config.py` – settings and environment (LLM + embedding model)
  - `database.py` – async SQLite (or `DATABASE_URL`) session and `documents` table
  - `embedding.py` – Ollama or OpenAI text embeddings for RAG (configurable via `EMBEDDING_BACKEND`)
  - `ingest.py` – async GovInfo open-data ingestion (`fetch_laws`, `ingest_laws`)
  - `llm.py` – thin OpenAI chat wrapper for RAG
- `data/` – created on first ingest; SQLite DB lives here by default
- `tests/` – basic smoke tests

### Getting started with uv

Create a virtual environment and install dependencies using uv:

```bash
cd ldi_us_publiclaws_rag

# Create and activate a local virtualenv
uv venv
source .venv/bin/activate  # or `.\.venv\Scripts\activate` on Windows

# Install all dependencies (including dev dependencies)
uv sync
```

To add dependencies later on:

```bash
# Runtime dependency
uv add some-package

# Dev-only dependency
uv add --dev some-dev-package
```

### Configuring credentials and embeddings

- **Chat (OpenAI)**  
  Set `OPENAI_API_KEY` in your environment or in a `.env` file. The chat command requires it.

- **Embeddings (default: Ollama)**  
  With `EMBEDDING_BACKEND=ollama` (default), ensure [Ollama](https://ollama.com) is installed and running, then pull an embedding model:

  ```bash
  ollama pull nomic-embed-text
  ```

  Optional env vars: `OLLAMA_BASE_URL` (default `http://localhost:11434`), `OLLAMA_EMBEDDING_MODEL` (default `nomic-embed-text`).

- **Embeddings (OpenAI)**  
  Set `EMBEDDING_BACKEND=openai` and `OPENAI_API_KEY`; the project will use OpenAI’s embedding model (e.g. `text-embedding-3-small` via `OPENAI_EMBEDDING_MODEL`).

Variables in a project-root `.env` file are loaded automatically.

### Running the CLI with uv

After syncing dependencies and configuring your API key, you can run the **CLI entrypoint** using `uv run`.

**Chat from the terminal**:

```bash
uv run laws-rag chat "Summarize the Clean Air Act."
```

Or with options:

```bash
uv run laws-rag chat \
  --system "You are an expert legal assistant for U.S. public law." \
  "Explain the main goals of the Clean Water Act."
```

**Ingest U.S. public laws from GovInfo** (async, with embeddings):

```bash
uv run laws-rag ingest
uv run laws-rag ingest --query "clean water" --page-size 10
uv run laws-rag ingest --tenant my-tenant --collection my-collection
```

Data is stored in `data/ldi_rag.db` by default. Set `DATABASE_URL` to use PostgreSQL or another backend. With the default Ollama embedding backend, ingestion does not require an API key; ensure Ollama is running and the embedding model is pulled.

**List indexed documents** (from the RAG store):

```bash
uv run laws-rag list
uv run laws-rag list --tenant default --collection laws --limit 20
```

**Check which embedding backend is used** (Ollama vs OpenAI):

```bash
uv run laws-rag embedding-info
```

When you run `ingest`, the first line also shows the active embedding backend and model (e.g. `Ollama nomic-embed-text @ http://localhost:11434`).

### Running the FastAPI server with uvicorn

The project also exposes a FastAPI app in `ldi_us_publiclaws_rag.api:app`. You typically:

- use **`uv run`** for short‑lived CLI commands (ingest jobs, local tools);
- use **`uvicorn`** to run a long‑lived HTTP API server (for frontends or other services).

Start the API server locally:

```bash
uv run uvicorn ldi_us_publiclaws_rag.api:app --reload --host 0.0.0.0 --port 8000
```

Then call it over HTTP:

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Summarize the Clean Air Act"}'

curl "http://localhost:8000/documents?tenant_id=default&collection=laws&limit=10"
```

**Conceptual difference**:

- `uv run laws-rag ...` runs a **one‑shot CLI command** as a process on your machine (or in a Job/CronJob).
- `uv run uvicorn ...` runs a **long‑running web server** that exposes the same capabilities as HTTP endpoints for other clients.

For help on the available commands:

```bash
uv run laws-rag --help
uv run laws-rag chat --help
uv run laws-rag ingest --help
uv run laws-rag list --help
uv run laws-rag embedding-info --help
```

### Testing and linting

Run the test suite:

```bash
uv run pytest
```

Run Ruff (linting and formatting checks):

```bash
uv run ruff check src tests
```

Run mypy (static typing):

```bash
uv run mypy src
```

### Next steps / customization ideas

- **RAG retrieval**: add a `rag.py` (or similar) that reads from the `documents` table, runs similarity search on `embedding`, and passes context into `llm.chat()`.
- **Vector store**: switch to PGVector, Qdrant, or Chroma and keep using `ingest_laws`-style pipelines with your chosen backend.
- **Configuration**: use `config.py` and env vars (`EMBEDDING_BACKEND`, `OLLAMA_EMBEDDING_MODEL`, `OPENAI_EMBEDDING_MODEL`, `DATABASE_URL`) for embedding backend, models, and DB.
