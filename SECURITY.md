# Security Policy

## Reporting a vulnerability

Please do not publish credentials, database connection strings, AWS keys, or exploit details in a public issue.

For a security-sensitive report, contact the repository owner privately through GitHub.

## Secrets

The project must never commit:

- AWS access keys or secret keys
- MongoDB Atlas connection strings containing credentials
- SES credentials
- API bearer tokens
- Private keys or certificates
- Local `.env` files

Production secrets are configured in Render environment variables.

## Runtime safeguards

- Email HTML is validated server-side before SES delivery.
- Digest unsubscribe tokens are HMAC-derived.
- Source failures are isolated from the rest of the ingestion pipeline.
- LLM output is enrichment, not source evidence.
