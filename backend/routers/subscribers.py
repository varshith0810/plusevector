"""Digest subscription. Public subscribe/unsubscribe for the trend email digest.

Subscribers are stored server-side; the digest sender reads recipients from here
and never from caller input (G4).
"""
import hashlib
import hmac
import os
import secrets

from fastapi import APIRouter, HTTPException, Query, Request

from lib.dates import utcnow
from lib.rate_limit import enforce_email_rate_limit, enforce_rate_limit
from lib.db import subscribers_col
from models.models import SubscribeRequest, SubscribeResponse, UnsubscribeResponse

router = APIRouter()


def unsubscribe_token(email: str) -> str:
    """Deterministic, non-guessable token so unsubscribe links stay valid and we
    never need to email a database id."""
    secret = os.environ.get("UNSUBSCRIBE_SECRET", "").strip()
    if not secret:
        raise RuntimeError("UNSUBSCRIBE_SECRET is not configured")
    return hmac.new(secret.encode(), email.lower().encode(), hashlib.sha256).hexdigest()[:32]


@router.post("/subscribe", response_model=SubscribeResponse)
async def subscribe(request: Request, payload: SubscribeRequest) -> SubscribeResponse:
    enforce_rate_limit(request, name="subscribe-ip", limit=10, window_seconds=900)
    email = payload.email.lower()
    enforce_email_rate_limit(request, email=email)
    now = utcnow()
    await subscribers_col.update_one(
        {"email": email},
        {
            "$set": {"email": email, "cadence": payload.cadence, "confirmed": True, "updated_at": now},
            "$setOnInsert": {"created_at": now, "token": secrets.token_hex(8)},
        },
        upsert=True,
    )
    return SubscribeResponse(
        ok=True,
        cadence=payload.cadence,
        message=f"Subscribed — you'll get the {payload.cadence} PulseVector digest.",
    )


@router.get("/unsubscribe", response_model=UnsubscribeResponse)
async def unsubscribe(
    request: Request,
    email: str = Query(...),
    token: str = Query(...),
) -> UnsubscribeResponse:
    enforce_rate_limit(request, name="unsubscribe-ip", limit=30, window_seconds=900)
    normalized = email.lower()
    try:
        expected = unsubscribe_token(normalized)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="Unsubscribe service is not configured") from exc
    if not hmac.compare_digest(token, expected):
        raise HTTPException(status_code=400, detail="Invalid unsubscribe link")
    result = await subscribers_col.delete_one({"email": normalized})
    if result.deleted_count == 0:
        return UnsubscribeResponse(ok=True, message="That address is already unsubscribed.")
    return UnsubscribeResponse(ok=True, message="Unsubscribed. You will not receive further digests.")
