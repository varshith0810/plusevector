# PulseVector — Emerging AI & Tech Signals Radar

PulseVector is a public, no-login radar for emerging AI and technology signals. It ingests public signals, detects emerging topics, ranks them by deterministic earliness + momentum, and uses Amazon Bedrock to explain why a trend is emerging.

## Production stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, TanStack Query
- **API:** FastAPI, PyMongo Async, Pydantic
- **AI:** Amazon Bedrock Runtime Converse API — Gemma 3 27B
- **Email:** Amazon SES v2
- **Database:** MongoDB Atlas
- **Hosting:** Render
- **Sources:** Reddit, X, Hugging Face, GitHub, arXiv

## Architecture

```text
                +----------------------+
                | Public signal APIs   |
                | Reddit / X / HF      |
                | GitHub / arXiv       |
                +----------+-----------+
                           |
                           v
+----------------+   +----+----------------+
| React / Vite   |-->| FastAPI on Render   |
| Render Static  |   | ingestion + scoring |
+----------------+   +----+-------+---------+
                           |       |
                           |       +------> Amazon Bedrock
                           |                Gemma 3 27B
                           |
                           +--------------> MongoDB Atlas
                           |
                           +--------------> Amazon SES
```

## Repository layout

```text
.
├── backend/                 # FastAPI service
│   ├── lib/                 # infrastructure/domain helpers
│   ├── models/              # Pydantic API contracts
│   ├── routers/             # HTTP route modules
│   ├── tests/               # API smoke/contract tests
│   ├── server.py            # application entry point
│   └── requirements.txt
├── frontend/                # React/Vite application
│   ├── src/components/
│   ├── src/pages/
│   ├── src/lib/
│   └── package.json
├── docs/                    # architecture, product, development docs
├── infra/                   # infrastructure notes
├── .github/workflows/       # CI
├── .env.example             # non-secret configuration template
└── render.yaml              # Render Blueprint
```

## Product surfaces

- Ranked Radar
- Newest Signals
- Pipeline & Sources
- Scoring Model
- Trend Dossier
- Score History
- Digest Subscription / Unsubscribe

## Trend pipeline

1. Ingest public source items.
2. Normalize and deduplicate.
3. Cluster with deterministic keyword/bigram/Jaccard logic.
4. Admit corroborated or high-engagement candidates.
5. Calculate deterministic earliness and momentum.
6. Enrich admitted trends with Amazon Bedrock.
7. Persist trends and immutable score history in MongoDB Atlas.
8. Expose ranked data through the public API.

If Bedrock enrichment fails, the pipeline uses deterministic data-derived fallback text rather than fabricating evidence.

## Scoring model

```text
EARLINESS = 100 · e^(−ln2 · oldest_item_age_hours / 24)

MOMENTUM  = 0.6 · min(100, 20·log10(1+engagement))
          + 0.4 · min(100, 50·log10(1+mentions_24h · source_diversity))

COMBINED  = 0.45 · EARLINESS + 0.55 · MOMENTUM
```

Identical input data produces deterministic ordering.

## Local development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

Frontend:

```bash
cd frontend
yarn install
yarn dev
```

See [docs/development.md](docs/development.md) for verification commands.

## Production deployment

Render uses the root `render.yaml` Blueprint with separate API and static frontend services. Each service has its own `rootDir`, so build/start paths remain isolated in the monorepo. citeturn0search0turn0search1

Production secrets belong in Render environment variables. Never commit AWS credentials or MongoDB connection strings.

See:
- [Architecture](docs/architecture.md)
- [Product specification](docs/product-spec.md)
- [Development guide](docs/development.md)
- [Infrastructure notes](infra/README.md)
