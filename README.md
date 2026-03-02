## LLM RAG scaffold (uv-based)

This repository is scaffolded as a modern Python LLM project using **uv** for dependency
management and a `src/` layout.

The example code is focused on building an LLM-backed RAG system for U.S. public laws, but the
structure is generic enough to adapt to other domains.

### Prerequisites

- **Python**: 3.10 or newer
- **uv**: see installation instructions at `https://docs.astral.sh/uv/getting-started/installation/`

You will also need access to an LLM provider. The sample code is wired for the OpenAI Python
library and expects an `OPENAI_API_KEY` in your environment.

### Project layout

- `pyproject.toml` – project metadata, dependencies, and uv configuration
- `src/ldi_us_publiclaws_rag/` – main package
  - `cli.py` – Typer-based command-line interface
  - `config.py` – simple settings and environment handling
  - `llm.py` – thin wrapper around the OpenAI client
- `tests/` – basic smoke tests

You can keep existing standalone scripts (like `open_data_ingest.py`) at the project root or move
them under `src/` over time.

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

### Configuring your OpenAI credentials

Set your API key in the environment:

```bash
export OPENAI_API_KEY="sk-..."  # or use a .env file
```

Alternatively, create a `.env` file in the project root:

```bash
echo 'OPENAI_API_KEY=sk-...' > .env
```

The sample LLM client will automatically load variables from `.env` if present.

### Running the CLI

After syncing dependencies and configuring your API key, you can run the CLI entrypoint using uv:

```bash
uv run laws-rag chat "Summarize the Clean Air Act."
```

Or with options:

```bash
uv run laws-rag chat \
  --system "You are an expert legal assistant for U.S. public law." \
  "Explain the main goals of the Clean Water Act."
```

For help on the available commands:

```bash
uv run laws-rag --help
uv run laws-rag chat --help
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

- **Hook up your own vector store** (Qdrant, Chroma, PGVector, etc.) and connect it to the LLM
  layer in `llm.py` or a new `rag.py` module.
- **Move ingestion code** (like `open_data_ingest.py`) into the `src/ldi_us_publiclaws_rag/`
  package and expose it via additional CLI commands (e.g. `laws-rag ingest`).
- **Add configuration profiles** (dev/prod) to `config.py` to control models, temperature, and
  data sources.
