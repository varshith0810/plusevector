# Security Policy

## Reporting a vulnerability

Please do not publish credentials, database connection strings, AWS keys, API tokens, or working exploit details in a public issue.

For a security-sensitive report, contact the repository owner privately through GitHub.

## Secrets

The project must never commit:

- AWS access keys or secret keys
- MongoDB Atlas connection strings containing credentials
- SES credentials
- API bearer tokens
- Private keys or certificates
- Local `.env` files
- Render environment exports or deployment logs containing secrets

Runtime secrets are configured in Render environment variables.

The application uses separate secrets for separate trust boundaries:

- `ADMIN_REFRESH_TOKEN` — manual pipeline refresh
- `CRON_SECRET` — scheduled digest webhooks
- `UNSUBSCRIBE_SECRET` — digest unsubscribe links
- `X_BEARER_TOKEN` — optional X ingestion

If any real credential is ever committed, assume it is compromised: revoke/rotate it first, then remove it from the repository history.

## Runtime safeguards

- Manual pipeline refresh is authenticated and rate-limited.
- Subscription and unsubscribe endpoints are rate-limited.
- Cron digest endpoints require a dedicated bearer secret and are rate-limited.
- Unsubscribe signing does not reuse the cron/admin secrets and fails closed when unconfigured.
- Public status responses omit detailed pipeline logs and raw provider errors.
- Bedrock source content is explicitly treated as untrusted data and Bedrock output is validated with Pydantic.
- API security headers are applied server-side; production uses HSTS.
- API documentation/OpenAPI is disabled in production.
- CORS defaults to a local development origin and production uses an explicit frontend origin.
- Vite development-server hosts are explicitly allowlisted; arbitrary hosts are not permitted.
- Email HTML is validated server-side before SES delivery.
- MongoDB identifiers and internal fields are not returned through public trend responses.
- Public API query limits are bounded.
- Source failures are isolated from the rest of the ingestion pipeline.
- LLM output is enrichment, not source evidence.

## Public Git history

The repository previously contained Emergent-related commit metadata in old commits, including `Emergent-Commit-Key` values. Those are not used by the current AWS implementation.

Because Git history is immutable from normal file deletion, removing those historical strings completely requires a repository history rewrite. If any historical value is confirmed to be an actual credential rather than build metadata, rotate/revoke it immediately before rewriting history.
