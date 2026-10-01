"""Digest subscription. Public subscribe/unsubscribe for the trend email digest.

Subscribers are stored server-side; the digest sender reads recipients from here
and never from caller input (G4).
"""
import hashlib
import hmac
import os
import secrets

from fastapi import APIRouter, HTTPException, Query

from lib.dates import utcnow
from lib.db import subscribers_col
from models.models import SubscribeRequest, SubscribeResponse, UnsubscribeResponse

router = APIRouter()


def unsubscribe_token(email: str) -> str:
    """Deterministic, non-guessable token so unsubscribe links stay valid and we
    never need to email a database id."""
    secret = os.environ.get("WEBHOOK_CRON_SECRET", "pulsevector-fallback-secret")
    return hmac.new(secret.encode(), email.lower().encode(), hashlib.sha256).hexdigest()[:32]


@router.post("/subscribe", response_model=SubscribeResponse)
async def subscribe(payload: SubscribeRequest) -> SubscribeResponse:
    email = payload.email.lower()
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
async def unsubscribe(email: str = Query(...), token: str = Query(...)) -> UnsubscribeResponse:
    normalized = email.lower()
    if not hmac.compare_digest(token, unsubscribe_token(normalized)):
        raise HTTPException(status_code=400, detail="Invalid unsubscribe link")
    result = await subscribers_col.delete_one({"email": normalized})
    if result.deleted_count == 0:
        return UnsubscribeResponse(ok=True, message="That address is already unsubscribed.")
    return UnsubscribeResponse(ok=True, message="Unsubscribed. You will not receive further digests.")
