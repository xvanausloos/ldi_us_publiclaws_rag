# Production image for LDI US Public Laws RAG API (Docker / K8s)
FROM python:3.12-slim

ENV UV_SYSTEM_PYTHON=1
RUN pip install --no-cache-dir uv

WORKDIR /app

# Dependencies and package install (no dev groups)
COPY pyproject.toml .
COPY src ./src
RUN uv sync --no-dev

EXPOSE 8000

# Run FastAPI with uvicorn
CMD ["uv", "run", "uvicorn", "ldi_us_publiclaws_rag.api:app", "--host", "0.0.0.0", "--port", "8000"]
