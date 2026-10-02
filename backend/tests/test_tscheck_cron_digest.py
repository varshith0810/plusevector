import os
import uuid

import httpx

BASE_URL = "http://localhost:8001"


def _load_secret():
    value = os.environ.get("WEBHOOK_CRON_SECRET")
    if value:
        return value
    try:
        with open("/app/backend/.env") as f:
            for line in f:
                if line.startswith("WEBHOOK_CRON_SECRET="):
                    return line.strip().split("=", 1)[1]
    except FileNotFoundError:
        pass
    raise AssertionError("WEBHOOK_CRON_SECRET not configured")


def test_cron_digest_daily_no_auth_rejected():
    with httpx.Client(timeout=30) as client:
        resp = client.post(f"{BASE_URL}/api/cron/digest-daily")
        assert resp.status_code == 401


def test_cron_digest_daily_wrong_auth_rejected():
    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"{BASE_URL}/api/cron/digest-daily",
            headers={"Authorization": "Bearer wrong-secret"},
        )
        assert resp.status_code == 401


def test_cron_digest_weekly_correct_auth_accepted_and_idempotent():
    secret = _load_secret()
    webhook_id = f"tscheck-wh-{uuid.uuid4().hex[:10]}"
    with httpx.Client(timeout=30) as client:
        first = client.post(
            f"{BASE_URL}/api/cron/digest-weekly",
            headers={
                "Authorization": f"Bearer {secret}",
                "X-Webhook-Id": webhook_id,
            },
        )
        assert first.status_code in (200, 202)
        body = first.json()
        assert body.get("accepted") is True

        second = client.post(
            f"{BASE_URL}/api/cron/digest-weekly",
            headers={
                "Authorization": f"Bearer {secret}",
                "X-Webhook-Id": webhook_id,
            },
        )
        assert second.status_code in (200, 202)
        assert "Duplicate" in second.json().get("message", "")
