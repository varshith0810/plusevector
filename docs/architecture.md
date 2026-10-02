# PulseVector Architecture

## Runtime

PulseVector is a two-service Render deployment backed by AWS and MongoDB Atlas.

```text
React/Vite static site
        |
        | HTTPS / JSON
        v
FastAPI API on Render
   |        |        |
   |        |        +--> Amazon SES v2
   |        |
   |        +-----------> Amazon Bedrock Runtime (Gemma 3 27B)
   |
   +-------------------> MongoDB Atlas

External signal sources:
Reddit · X · Hugging Face · GitHub · arXiv
```

## Repository boundaries

- `backend/` — FastAPI service, ingestion pipeline, persistence, Bedrock enrichment, and email.
- `frontend/` — React/Vite public dashboard.
- `infra/` — deployment and cloud architecture notes.
- `docs/` — product and engineering documentation.
- `render.yaml` — Render Blueprint for the two deployed services.

## Data flow

1. Source adapters fetch public signals.
2. The pipeline normalizes and deduplicates items.
3. Deterministic keyword/Jaccard clustering forms candidate topics.
4. Earliness and momentum are calculated deterministically.
5. Amazon Bedrock enriches admitted trends with human-readable summaries.
6. Trends and immutable score history are persisted in MongoDB Atlas.
7. The API exposes ranked, newest, accelerating, history, source, status, and subscription endpoints.
8. Amazon SES sends digest emails to server-side subscribers.

## Reliability rules

- A source failure must not stop the complete pipeline.
- LLM failure falls back to deterministic data-derived enrichment.
- Public API endpoints never expose database internals.
- Credentials are supplied through deployment secrets and are never committed.
- Generated artifacts, dependency directories, bytecode, and environment files are excluded from Git.
