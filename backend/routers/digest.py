"""Email digest: cron-triggered daily/weekly top-trends email.

Recipients come from server-side subscriber records and the HTML comes from the
server-side template below — never from caller input.
"""
import asyncio
import logging
import os
from html import escape
from urllib.parse import quote

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Request

from lib.auth import require_bearer_secret
from pymongo.errors import DuplicateKeyError
from lib.dates import utcnow
from lib.rate_limit import enforce_rate_limit
from lib.db import digest_runs_col, subscribers_col, trends_col
from lib.email_sender import EMAIL_FROM_NAME, email_enabled, send_email
from models.models import DigestResult
from routers.subscribers import unsubscribe_token
from routers.trends import SORT_KEYS_RANKED

router = APIRouter()
logger = logging.getLogger(__name__)

APP_URL = (os.environ.get("PUBLIC_APP_URL") or "http://localhost:3000").rstrip("/")
TOP_N = 6


def _require_cron_auth(authorization: str | None) -> None:
    require_bearer_secret(authorization, env_name="CRON_SECRET", missing_status=503)


def _render_digest(trends: list[dict], cadence: str, email: str) -> tuple[str, str]:
    window = "today" if cadence == "daily" else "this week"
    subject = f"{EMAIL_FROM_NAME}: top emerging AI & tech trends {window}"

    rows = []
    for i, t in enumerate(trends, start=1):
        trend_id = str(t.get("id", ""))
        detail = f"{APP_URL}/trends/{quote(trend_id)}"
        category = escape(str(t.get("category", "")))
        title = escape(str(t.get("title", "")))
        summary = escape(str(t.get("summary", "")))
        why_trending = escape(str(t.get("why_trending", "")))
        platforms = ", ".join(escape(str(p)) for p in t.get("source_platforms", []))
        score = float(t.get("combined_score") or 0.0)

        row = (
            '<tr><td style="padding:16px 0;border-bottom:1px solid #e3e8ef">'
            '<div style="font:600 12px Arial,sans-serif;color:#0f766e;letter-spacing:1px">'
            f"{i:02d} &middot; {category} &middot; SCORE {score:.1f}</div>"
            '<div style="font:700 17px Arial,sans-serif;color:#0b1220;margin:6px 0">'
            f'<a href="{detail}" style="color:#0b1220;text-decoration:none">{title}</a></div>'
            '<div style="font:400 14px/1.6 Arial,sans-serif;color:#44505f">'
            f"{summary}</div>"
            '<div style="font:400 13px/1.6 Arial,sans-serif;color:#5b6675;margin-top:8px">'
            '<strong style="color:#0f766e">Why it is trending:</strong> '
            f"{why_trending}</div>"
            '<div style="font:400 12px Arial,sans-serif;color:#8a93a0;margin-top:8px">'
            f'Sources: {platforms} &middot; '
            f'<a href="{detail}" style="color:#0f766e">Open dossier</a></div>'
            "</td></tr>"
        )
        rows.append(row)

    unsub = (
        f"{APP_URL}/unsubscribe?email={quote(email)}"
        f"&token={unsubscribe_token(email)}"
    )
    row_table = "".join(rows)

    html = (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        'style="background:#f4f6f9;padding:24px 0"><tr><td align="center">'
        '<table role="presentation" width="600" cellpadding="0" cellspacing="0" '
        'style="background:#ffffff;border-radius:8px;padding:28px">'
        '<tr><td style="font:700 20px Arial,sans-serif;color:#0b1220">'
        f"{escape(EMAIL_FROM_NAME)}</td></tr>"
        '<tr><td style="font:400 13px Arial,sans-serif;color:#5b6675;padding-top:4px">'
        f"Your {escape(cadence)} radar of emerging AI &amp; technology trends, ranked by "
        "earliness and momentum.</td></tr>"
        f'<tr><td><table role="presentation" width="100%">{row_table}</table></td></tr>'
        '<tr><td style="padding-top:20px">'
        f'<a href="{APP_URL}/" style="background:#0f766e;color:#ffffff;font:600 14px Arial,sans-serif;'
        'padding:11px 18px;border-radius:6px;text-decoration:none;display:inline-block">'
        "View the full radar</a></td></tr>"
        '<tr><td style="font:400 12px/1.6 Arial,sans-serif;color:#8a93a0;padding-top:22px;'
        'border-top:1px solid #e3e8ef;margin-top:16px">'
        f"Sent by {escape(EMAIL_FROM_NAME)} because you subscribed to the "
        f"{escape(cadence)} digest. "
        f'<a href="{unsub}" style="color:#0f766e">Unsubscribe</a>.<br>'
        "We never ask for your password or payment details by email."
        "</td></tr></table></td></tr></table>"
    )
    return subject, html


async def _send_digest(cadence: str, run_id: str) -> None:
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
            except Exception as exc:
                failed += 1
                logger.error("Digest send failed: %s", type(exc).__name__)
            await asyncio.sleep(0.2)
        await digest_runs_col.update_one(
            {"run_id": run_id},
            {"$set": {"status": "done", "sent": sent, "failed": failed, "finished_at": utcnow()}},
        )
    except Exception:
        logger.exception("Digest run failed")
        await digest_runs_col.update_one(
            {"run_id": run_id},
            {"$set": {"status": "error", "finished_at": utcnow()}},
        )


async def _handle_cron(
    cadence: str,
    request: Request,
    background: BackgroundTasks,
    authorization: str | None,
    webhook_id: str | None,
) -> DigestResult:
    _require_cron_auth(authorization)
    enforce_rate_limit(request, name=f"cron-{cadence}", limit=6, window_seconds=300)
    if webhook_id and len(webhook_id) > 128:
        raise HTTPException(status_code=400, detail="Webhook id is too long")
    run_id = webhook_id or f"{cadence}-{utcnow().isoformat()}"

    existing = await digest_runs_col.find_one({"run_id": run_id})
    if existing:
        return DigestResult(
            accepted=True,
            cadence=cadence,
            recipients=0,
            message="Duplicate delivery acknowledged",
        )

    recipients = await subscribers_col.count_documents({"cadence": cadence})
    try:
        await digest_runs_col.insert_one(
            {
                "run_id": run_id,
                "cadence": cadence,
                "status": "queued",
                "queued_at": utcnow(),
                "recipients": recipients,
            }
        )
    except DuplicateKeyError:
        # A concurrent retry won the unique run_id race.
        return DigestResult(
            accepted=True,
            cadence=cadence,
            recipients=0,
            message="Duplicate delivery acknowledged",
        )
    if not email_enabled():
        await digest_runs_col.update_one(
            {"run_id": run_id},
            {"$set": {"status": "skipped-email-disabled"}},
        )
        return DigestResult(
            accepted=True,
            cadence=cadence,
            recipients=recipients,
            message="SES sender not configured; nothing sent",
        )

    background.add_task(_send_digest, cadence, run_id)
    return DigestResult(
        accepted=True,
        cadence=cadence,
        recipients=recipients,
        message=f"Queued {cadence} digest for {recipients} subscriber(s)",
    )


@router.post("/cron/digest-daily", response_model=DigestResult)
async def cron_digest_daily(
    request: Request,
    background: BackgroundTasks,
    authorization: str | None = Header(default=None),
    x_webhook_id: str | None = Header(default=None),
) -> DigestResult:
    return await _handle_cron("daily", request, background, authorization, x_webhook_id)


@router.post("/cron/digest-weekly", response_model=DigestResult)
async def cron_digest_weekly(
    request: Request,
    background: BackgroundTasks,
    authorization: str | None = Header(default=None),
    x_webhook_id: str | None = Header(default=None),
) -> DigestResult:
    return await _handle_cron("weekly", request, background, authorization, x_webhook_id)
