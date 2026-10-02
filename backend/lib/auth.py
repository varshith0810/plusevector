"""Fail-closed authentication helpers for server-only operations."""
import hmac
import os

from fastapi import HTTPException


def require_bearer_secret(
    authorization: str | None,
    *,
    env_name: str,
    missing_status: int = 503,
) -> None:
    secret = os.environ.get(env_name, "").strip()
    if not secret:
        raise HTTPException(
            status_code=missing_status,
            detail="Protected operation is not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    supplied = authorization.removeprefix("Bearer ").strip()
    if not supplied or not hmac.compare_digest(supplied, secret):
        raise HTTPException(status_code=401, detail="Unauthorized")
