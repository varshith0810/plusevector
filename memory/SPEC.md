# PulseVector — Emerging AI & Tech Signals Radar (SPEC)

## What the app does
Public, no-login web app that watches AI/tech conversations across public sources and
surfaces emerging trends early. Every trend carries a title, short summary, plain-language
Why it's trending explanation, and links to the real source items.

## Data model
The application keeps the existing document model, now backed by Amazon DocumentDB in
production and PyMongo Async. Collections are trends, raw_items, trend_meta,
pipeline_runs, score_history, subscribers, and digest_runs.

## Pipeline
1. Ingest — httpx adapters for Reddit, X, Hugging Face, GitHub, and arXiv.
2. Cluster — deterministic keyword extraction, bigrams, rare-keyword matching, and
   union-find/Jaccard clustering.
3. Admission — a trend needs at least 2 corroborating items or 1 item with at least 150 engagement.
4. Score — deterministic earliness + momentum formulas; identical input produces the same ordering.
5. Enrich — Amazon Bedrock Runtime Converse generates title/summary/why_trending from
   the clustered public items only. Results are cached by cluster signature and a
   deterministic data-derived fallback is used if inference fails.
6. Prune — stale (>7d) or under-admitted trends are removed.

## AWS runtime
- Amazon Bedrock — LLM enrichment.
- Amazon DocumentDB — persistence.
- Amazon SES — daily/weekly digest email.
- AWS Lambda + Amazon EventBridge Scheduler — production scheduled jobs.
- S3 + CloudFront — recommended frontend hosting.
- ECS/Fargate or App Runner — recommended long-running FastAPI hosting.

The existing external source adapters remain external because they are the systems being
monitored, not infrastructure dependencies to replace.

## Scheduler
For local development, the existing asyncio scheduler can remain enabled.
For production, set ENABLE_INTERNAL_SCHEDULER=false and RUN_BOOTSTRAP=false, then use
backend/lambda_scheduler.py with EventBridge Scheduler:
- every 10 minutes: pipeline
- daily 09:00 Asia/Kolkata: daily digest
- Monday 09:00 Asia/Kolkata: weekly digest

## API
The public API surface is unchanged: trends, feed, trend history, accelerating trends,
manual refresh, status, subscribe/unsubscribe, digest endpoints, and health.

The /api/cron/* endpoints remain only as backward-compatible HTTP-triggered digest
endpoints. Production AWS scheduling should call the Lambda directly.

## Email
Amazon SES sends the server-rendered digest. Recipients come only from server-side
subscriber records. The existing structural safety gate and HMAC unsubscribe link remain.

## Frontend
Vite + React 19 + TypeScript + Tailwind v4 + TanStack Query. Public dashboard behavior
and API contract remain unchanged.

## Vector note
Despite the repository name, the current product has no embedding model, vector database,
or semantic vector index. Topic grouping is deterministic keyword/Jaccard clustering.
No artificial vector service was introduced during this migration because doing so would
change the current product behavior without a concrete requirement.

## Historical artifacts
Old test reports may reference the former Emergent preview environment. They are retained
as historical test evidence rather than rewritten as if those historical runs occurred on AWS.