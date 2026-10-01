# PulseVector — Emerging AI & Tech Signals Radar

Public, no-login web app that ingests AI/technology signals from free public sources,
detects and ranks emerging trends by an **earliness + momentum** score, and explains each
trend in plain language with verifiable source links.

## Surfaces
- **Ranked Radar** (`/`) — trends ranked by combined earliness+momentum score, with filter
  pills, keyword search, live source-health sidebar and the ranking formula.
- **Newest Signals** (`/newest`) — newly detected trends, newest first.
- **Pipeline & Sources** (`/pipeline`) — refresh trigger, per-source ingestion health
  matrix, run log, scoring formulas.
- **Scoring Model** (`/model`) — the exact, current scoring definitions.
- **Trend dossier** (`/trends/:id`) — telemetry, summary, why-it's-trending analysis and
  linked source evidence.

## Sources (free / public)
| Source | Method | Notes |
|---|---|---|
| Hugging Face | `api/daily_papers` + trending models | key-free |
| GitHub | search API, repos created ≤ 7d | key-free (rate-limited) |
| arXiv | Atom API, cs.AI/CL/LG/CV | key-free |
| Reddit | public JSON | blocked from datacenter IPs (403) — reported honestly |
| X | API v2 recent search | needs `X_BEARER_TOKEN` in `backend/.env` |

## Stack
- **Backend** — FastAPI + motor (MongoDB), Pydantic v2 models, background asyncio
  scheduler (auto-refresh every 10 min). All routes on `api_router` under `/api`
  (`backend/server.py`); adapters in `backend/routers/sources.py`; pipeline in
  `backend/routers/pipeline.py`.
- **Frontend** — Vite + React 19 + TypeScript strict + Tailwind v4, TanStack Query,
  motion, sonner. Typed fetch layer in `frontend/src/lib/api.ts` calls relative `/api`
  paths only.

## Trend scoring (v1, deterministic)
```
EARLINESS = 100 · e^(−ln2 · oldest_item_age_hours / 24)
MOMENTUM  = 0.6 · min(100, 20·log10(1+engagement))
          + 0.4 · min(100, 50·log10(1+mentions_24h · source_diversity))
COMBINED  = 0.45 · EARLINESS + 0.55 · MOMENTUM
```
A cluster becomes a trend when corroborated by ≥2 items, or as a single standout
(≥150 engagement). Same input data → same ordering (PRD AC5).

Trend summaries and "why it's trending" texts are LLM-generated (OpenAI gpt-5.4 via the
Emergent universal key, cached by cluster signature) strictly from the clustered public
items — never fabricated. If generation fails, a data-derived fallback is used.

## Run
- Backend: `uvicorn server:app --port 8001` in `backend/` (supervisor program `backend`).
- Frontend: `yarn dev` in `frontend/` (supervisor program `frontend`, port 3000, `/api`
  proxied to :8001).
- Mongo: local `mongod`, db `pulsevector`.
- Env (`backend/.env`): `MONGO_URL`, `DB_NAME`, `EMERGENT_LLM_KEY`, `CORS_ORIGINS`,
  `AUTO_INTERVAL_SECONDS`, `X_BEARER_TOKEN` (optional).
