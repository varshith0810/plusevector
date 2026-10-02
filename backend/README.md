# PulseVector API

FastAPI service responsible for ingestion, trend scoring, Bedrock enrichment, MongoDB persistence, source health, and SES digest delivery.

## Run locally

```bash
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

## Runtime dependencies

- FastAPI
- PyMongo Async
- Pydantic
- HTTPX
- boto3
- Amazon Bedrock Runtime
- Amazon SES v2
- MongoDB Atlas

## Health

```text
GET /api/health
```

## Main API groups

- `/api/trends`
- `/api/feed`
- `/api/accelerating`
- `/api/status`
- `/api/refresh`
- `/api/subscribe`
- `/api/unsubscribe`
- `/api/cron/*`

The API is intentionally public for dashboard reads. Subscriber and digest controls remain server-side and protected where required.
