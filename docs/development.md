# Development Guide

## Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

Environment variables are documented in the root `.env.example`.

## Frontend

```bash
cd frontend
yarn install
yarn dev
```

For local API calls, set:

```env
VITE_API_BASE_URL=http://localhost:8001/api
```

## Verification

Backend:

```bash
cd backend
python -m compileall -q .
```

Frontend:

```bash
cd frontend
yarn typecheck
yarn build
```

API smoke tests expect a running API:

```bash
cd backend
pytest
```

## Production rules

- Never commit `.env`, cloud credentials, database URIs, certificates, or private keys.
- Never commit `node_modules`, Python bytecode, virtual environments, or generated test reports.
- Keep public API contracts stable unless the frontend is updated in the same change.
- Prefer small, reviewable commits.
- Validate backend compilation and frontend typecheck/build before merging.
