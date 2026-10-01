# PulseVector — Emerging AI & Tech Signals Radar (SPEC)

## What the app does
Public, no-login web app that watches AI/tech conversations across public sources and
surfaces emerging trends early. Every trend carries: title, short summary, a plain-language
"Why it's trending" explanation, and links to the real source items (PRD AC1–AC7).

## Data model (MongoDB, db `pulsevector`)
- `trends` — one doc per detected trend. `id` = `sig-<sha1[:16]>` of top cluster keywords
  (stable identity across runs). Embeds `sources` (top 8 SourceRef: platform, title, url,
  author, published_at, engagement, snippet, external_id), scores (earliness/momentum/
  combined, 0–100), `keywords`, `mention_count` (cumulative distinct external ids), 
  `first_detected_at`, `last_seen_at`, `latest_item_at`.
- `raw_items` — every ingested public item, unique on (platform, external_id). Idempotent.
- `trend_meta` — LLM briefing cache keyed by cluster signature (dedupes LLM spend).
- `pipeline_runs` — one doc per run: duration, counts, per-source status, log lines.
- `score_history` — one immutable point per (trend_id, run_at): earliness/momentum/combined
  + mention_count/total_engagement. Unique index on (trend_id, run_at). Powers the history
  chart and the "accelerating now" ranking.
- `subscribers` — digest recipients: email (unique), cadence (`daily`|`weekly`), created_at.
- `digest_runs` — one doc per cron delivery keyed by `run_id` for idempotency + send stats.

## Pipeline (backend/routers/pipeline.py)
1. **Ingest** (httpx, key-free public APIs): Reddit (often 403 from DC IPs — reported
   honestly, never fabricated), X (needs X_BEARER_TOKEN else "unconfigured"),
   Hugging Face (daily_papers + trending models), GitHub (repos created ≤7d by stars),
   arXiv (cs.AI/CL/LG/CV newest).
2. **Cluster**: keyword extraction (stopwords + bigrams) → union-find on shared rare
   keywords / Jaccard ≥ 0.28.
3. **Admission**: cluster is a trend if ≥2 items (corroborated) or 1 item with ≥150
   engagement.
4. **Score (deterministic, AC5)**: EARLINESS = 100·e^(−ln2·oldest_age_h/24);
   MOMENTUM = 0.6·min(100,20·log10(1+engagement)) + 0.4·min(100,50·log10(1+mentions24h·
   source_diversity)); COMBINED = 0.45·EARLINESS + 0.55·MOMENTUM. Ties: first_detected,
   then title.
5. **Enrich**: LLM (Emergent universal key → OpenAI gpt-5.4 via emergentintegrations
   stream_message) writes title/summary/why_trending strictly from cluster items, cached by
   signature. Fallback = data-derived heuristic text. Existing trends matched to new
   clusters by ≥2 shared top keywords (prevents duplicates + LLM churn).
6. **Prune**: each run re-scores non-refreshed trends from stored evidence; deletes trends
   stale >7d or failing admission.

## Scheduler
Runs every AUTO_INTERVAL_SECONDS (600s) via asyncio task in server.py lifespan; bootstrap
run at startup when store is empty; POST /api/refresh triggers manual runs.

## API (all on api_router, prefix /api)
- GET /api/trends?limit&offset&source — ranked by combined score
- GET /api/trends/{id} — detail with embedded sources
- GET /api/trends/{id}/history?limit — score points oldest-first + delta_combined/window
- GET /api/accelerating?limit — biggest positive combined-score risers (needs ≥2 points)
- GET /api/feed?limit&offset&source — newly detected trends, newest first (AC7)
- POST /api/refresh — trigger run (started=false if already running)
- GET /api/status — running flag, last/next run, per-source health, log
- POST /api/subscribe {email, cadence} — digest signup (422 on bad email)
- GET /api/unsubscribe?email&token — HMAC-token unsubscribe (400 on bad token)
- POST /api/cron/digest-daily | /api/cron/digest-weekly — cron-only, Bearer
  WEBHOOK_CRON_SECRET; 401 otherwise. Acks immediately, sends in a background task,
  idempotent on X-Webhook-Id.
- GET /api/health

## Email digest
Emergent-managed Resend proxy via `lib/email_sender.py` (`EMERGENT_EMAIL_KEY`,
`EMAIL_FROM_NAME=PulseVector`). The playbook's `_assert_safe_email` guardrail gate runs on
every send. Recipients come only from the `subscribers` collection; HTML comes only from the
server-side template in `routers/digest.py` (no caller-supplied recipient/subject/body).
Every email carries an HMAC unsubscribe link to `/unsubscribe` on this app's own domain.
Schedule lives in `.emergent/crons.yml`: daily 09:00 IST, weekly Monday 09:00 IST.

## Trend history
`score_history` gets one point per trend per pipeline run (written in `_upsert_trend`). The
detail dossier renders a hand-rolled SVG multi-series chart (combined/earliness/momentum —
no charting dependency); trend cards and the accelerating panel render a compact sparkline.
`/api/accelerating` ranks trends by `last.combined − first.combined` over their recorded
window, excluding anything with <2 points or a non-positive delta — so it is empty until
trends have been scored across at least two runs, which is correct, not a bug.

## Frontend (Vite + React 19 + TS strict + Tailwind v4, port 3000, /api proxied)
Pages: `/` Ranked Radar (+ accelerating-now panel, digest subscribe form, source health
sidebar, formula card), `/newest` newest-first feed, `/pipeline` ingestion console (refresh,
source matrix, run log, formulas), `/model` scoring model doc, `/trends/:id` detail dossier
with the score-history chart, `/unsubscribe` digest unsubscribe confirmation. TanStack Query
everywhere; status polls faster while running and invalidates trends/feed when a run
completes. Design: Neo-Terminal dark (#090B10 page, #00E599 accent), JetBrains Mono
headings, IBM Plex Sans body, motion entrance animations, full data-testid coverage.

## Auth
None (public MVP per PRD AC1). No accounts, no login. memory/test_credentials.md notes this.

## Known environment limits (honest, surfaced in UI)
- Reddit returns 403 from datacenter IPs → source shows ERROR, app still satisfies AC3
  (3 live sources: GitHub, Hugging Face, arXiv).
- X requires a paid/credentialed API → shows UNCONFIGURED; set X_BEARER_TOKEN in
  backend/.env (then `sudo supervisorctl restart backend`) to enable the adapter. The
  adapter is fully written and requests `expansions=author_id` for real @handles.
- `/api/accelerating` and the detail history chart need ≥2 pipeline runs per trend before
  they show a curve; with auto-refresh at 10 min this fills in on its own.
