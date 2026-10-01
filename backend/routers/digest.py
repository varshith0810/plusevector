"""Email digest: cron-triggered daily/weekly top-trends email.

Recipients come from the subscribers collection and the HTML comes from the
server-side template below — never from caller input (G4). The cron endpoint
acks immediately and does the sending in a background task.
"""
import asyncio
import hmac
import logging
import os
from html import escape
from urllib.parse import quote

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request

from lib.dates import utcnow
from lib.db import digest_runs_col, subscribers_col, trends_col
from lib.email_sender import EMAIL_FROM_NAME, email_enabled, send_email
from models.models import DigestResult
from routers.subscribers import unsubscribe_token
from routers.trends import SORT_KEYS_RANKED

router = APIRouter()
logger = logging.getLogger(__name__)

APP_URL = (os.environ.get("PUBLIC_APP_URL") or "https://build-hub-1053.preview.emergentagent.com").rstrip("/")
TOP_N = 6


def _require_cron_auth(authorization: str | None) -> None:
    secret = os.environ.get("WEBHOOK_CRON_SECRET", "")
    if not secret:
        raise HTTPException(status_code=401, detail="Unauthorized")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    if not hmac.compare_digest(authorization.removeprefix("Bearer "), secret):
        raise HTTPException(status_code=401, detail="Unauthorized")


def _render_digest(trends: list[dict], cadence: str, email: str) -> tuple[str, str]:
    """Server-side template. All interpolation is escaped; every link is an
    absolute https URL on this app's own domain (G3)."""
    window = "today" if cadence == "daily" else "this week"
    subject = f"{EMAIL_FROM_NAME}: top emerging AI & tech trends {window}"

    rows = []
    for i, t in enumerate(trends, start=1):
        detail = f"{APP_URL}/trends/{quote(str(t['id']))}"
        platforms = ", ".join(escape(p) for p in t.get("source_platforms", []))
        score = float(t.get("combined_score") or 0.0)
        rows.append(
            f'<tr><td style="padding:16px 0;border-bottom:1px solid #e3e8ef">'
            f'<div style="font:600 12px Arial,sans-serif;color:#0f766e;letter-spacing:1px">'
            f'{i:02d} &middot; {escape(str(t.get("category", "")))} &middot; SCORE {score:.1f}</div>'
            f'<div style="font:700 17px Arial,sans-serif;color:#0b1220;margin:6px 0">'
            f'<a href="{detail}" style="color:#0b1220;text-decoration:none">{escape(str(t.get("title", "")))}</a></div>'
            f'<div style="font:400 14px/1.6 Arial,sans-serif;color:#44505f">{escape(str(t.get("summary", "")))}</div>'
            f'<div style="font:400 13px/1.6 Arial,sans-serif;color:#5b6675;margin-top:8px">'
            f'<strong style="color:#0f766e">Why it\'s trending:</strong> {escape(str(t.get("why_trending", "")))}</div>'
            f'<div style="font:400 12px Arial,sans-serif;color:#8a93a0;margin-top:8px">Sources: {platforms}'
            f' &middot; <a href="{detail}" style="color:#0f766e">Open dossier</a></div>'
            f"</td></tr>"
        )

    unsub = f"{APP_URL}/unsubscribe?email={quote(email)}&token={unsubscribe_token(email)}"
    html = (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="background:#f4f6f9;padding:24px 0"><tr><td align="center">'
        f'<table role="presentation" width="600" cellpadding="0" cellspacing="0" '
        f'style="background:#ffffff;border-radius:8px;padding:28px">'
        f'<tr><td style="font:700 20px Arial,sans-serif;color:#0b1220">'
        f'{escape(EMAIL_FROM_NAME)}</td></tr>'
        f'<tr><td style="font:400 13px Arial,sans-serif;color:#5b6675;padding-top:4px">'
        f'Your {escape(cadence)} radar of emerging AI &amp; technology trends, ranked by '
        f'earliness and momentum.</td></tr>'
        f"<tr><td><table role=\"presentation\" width=\"100%\">{''.join(rows)}</table></td></tr>"
        f'<tr><td style="padding-top:20px">'
        f'<a href="{APP_URL}/" style="background:#0f766e;color:#ffffff;font:600 14px Arial,sans-serif;'
        f'padding:11px 18px;border-radius:6px;text-decoration:none;display:inline-block">'
        f'View the full radar</a></td></tr>'
        f'<tr><td style="font:400 12px/1.6 Arial,sans-serif;color:#8a93a0;padding-top:22px;'
        f'border-top:1px solid #e3e8ef;margin-top:16px">'
        f'Sent by {escape(EMAIL_FROM_NAME)} because you subscribed to the {escape(cadence)} digest. '
        f'<a href="{unsub}" style="color:#0f766e">Unsubscribe</a>.<br>'
        f'We never ask for your password or payment details by email.'
        f"</td></tr></table></td></tr></table>"
    )
    return subject, html


async def _send_digest(cadence: str, run_id: str) -> None:
    """Background worker: fetch top trends once, then fan out per subscriber."""
    try:
        trends = await trends_col.find({}, {"_id": 0}).sort(SORT_KEYS_RANKED).limit(TOP_N).to_list(TOP_N)
        if not trends:
            logger.info("Digest skipped: no trends available")
            await digest_runs_col.update_one(
                {"run_id": run_id},
                {"$set": {"status": "skipped-no-trends", "finished_at": utcnow()}},
            )
            return
        recipients = await subscribers_col.find({"cadence": cadence}, {"_id": 0}).to_list(2000)
        sent, failed = 0, 0
        for sub in recipients:
            try:
                subject, html = _render_digest(trends, cadence, sub["email"])
                await send_email(to=sub["email"], subject=subject, html=html)
                sent += 1
            except Exception as exc:  # noqa: BLE001 — one bad address must not stop the batch
                failed += 1
                logger.error(f"Digest send failed for a subscriber: {type(exc).__name__}")
            await asyncio.sleep(0.2)
        await digest_runs_col.update_one(
            {"run_id": run_id},
            {"$set": {"status": "done", "sent": sent, "failed": failed, "finished_at": utcnow()}},
        )
        logger.info(f"Digest '{cadence}' complete: {sent} sent, {failed} failed")
    except Exception as exc:  # noqa: BLE001
        logger.error(f"Digest run failed: {exc}")
        await digest_runs_col.update_one(
            {"run_id": run_id}, {"$set": {"status": "error", "finished_at": utcnow()}}
        )


async def _handle_cron(cadence: str, request: Request, background: BackgroundTasks,
                       authorization: str | None, webhook_id: str | None) -> DigestResult:
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    _require_cron_auth(authorization)
    try:
        envelope = await request.json()
    except Exception:  # noqa: BLE001 — empty body is acceptable
        envelope = {}
    run_id = webhook_id or envelope.get("run_id") or f"{cadence}-{utcnow().isoformat()}"

    existing = await digest_runs_col.find_one({"run_id": run_id})
    if existing:
        return DigestResult(accepted=True, cadence=cadence, recipients=0,
                            message="Duplicate delivery acknowledged")

    recipients = await subscribers_col.count_documents({"cadence": cadence})
    await digest_runs_col.insert_one(
        {"run_id": run_id, "cadence": cadence, "status": "queued",
         "queued_at": utcnow(), "recipients": recipients}
    )
    if not email_enabled():
        await digest_runs_col.update_one(
            {"run_id": run_id}, {"$set": {"status": "skipped-email-disabled"}}
        )
        return DigestResult(accepted=True, cadence=cadence, recipients=recipients,
                            message="Email key not configured; nothing sent")

    background.add_task(_send_digest, cadence, run_id)
    return DigestResult(accepted=True, cadence=cadence, recipients=recipients,
                        message=f"Queued {cadence} digest for {recipients} subscriber(s)")


@router.post("/cron/digest-daily", response_model=DigestResult)
async def cron_digest_daily(
    request: Request,
    background: BackgroundTasks,
    authorization: str | None = Header(default=None),
    x_webhook_id: str | None = Header(default=None),
) -> DigestResult:
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    return await _handle_cron("daily", request, background, authorization, x_webhook_id)


@router.post("/cron/digest-weekly", response_model=DigestResult)
async def cron_digest_weekly(
    request: Request,
    background: BackgroundTasks,
    authorization: str | None = Header(default=None),
    x_webhook_id: str | None = Header(default=None),
) -> DigestResult:
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    return await _handle_cron("weekly", request, background, authorization, x_webhook_id)
