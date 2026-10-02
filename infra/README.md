# PulseVector infrastructure

## Current production deployment

| Capability | Current service |
|---|---|
| API runtime | Render Web Service |
| Frontend | Render Static Site |
| LLM enrichment | Amazon Bedrock Runtime |
| Database | MongoDB Atlas |
| Email | Amazon SES v2 |
| Scheduling | FastAPI internal scheduler on the current Render deployment |
| Source data | Reddit, X, Hugging Face, GitHub, arXiv |

The repository intentionally does not contain AWS or database credentials.

## AWS

### Bedrock

The API uses the Bedrock Runtime Converse API. The deployed model is configured with:

- `AWS_REGION=ap-south-1`
- `BEDROCK_MODEL_ID=google.gemma-3-27b-it`

The Render runtime identity should have only the Bedrock actions required by the selected model.

### SES

Set `EMAIL_FROM` to the verified SES sender. Keep the sender and recipient handling on the server. Do not accept AWS credentials from HTTP requests.

### IAM

For the current Render Hobby/free-style deployment, AWS access is supplied through Render secrets. Use a dedicated least-privilege IAM identity rather than personal administrator credentials.

Recommended permissions are limited to the selected Bedrock model invocation and SES sending.

## MongoDB Atlas

The production database is MongoDB Atlas.

Configure:

- `MONGODB_URI`
- `DB_NAME`

Atlas Network Access must permit the Render service's outbound traffic. Prefer the smallest practical IP allowlist for production; `0.0.0.0/0` should only be used as a temporary connectivity diagnostic.

## Scheduling

The current Render deployment keeps the application scheduler enabled because the service is deployed on the existing low-cost Render setup.

For a higher-availability production environment, move scheduled work out of the web process into a dedicated worker/cron architecture. The application pipeline is already factored so that the pipeline and digest operations can be invoked independently.

## Render

The root `render.yaml` defines two services:

1. `pulsevector-api` — Python/FastAPI service rooted at `backend/`.
2. `pulsevector-frontend` — Vite static site rooted at `frontend/`.

The Blueprint also uses service-specific build filters so backend changes do not unnecessarily rebuild the frontend and vice versa.

## Operational checklist

Before production changes:

- Verify `/api/health`.
- Verify MongoDB Atlas connectivity.
- Verify Bedrock model invocation.
- Verify SES sender verification.
- Check pipeline source health.
- Confirm frontend `VITE_API_BASE_URL`.
- Keep all secrets in Render environment variables.
