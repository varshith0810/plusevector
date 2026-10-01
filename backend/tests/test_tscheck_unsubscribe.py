import hashlib
import hmac
import uuid

import httpx

BASE_URL = "http://localhost:8001"


def _load_secret():
    with open("/app/backend/.env") as f:
        for line in f:
            if line.startswith("WEBHOOK_CRON_SECRET="):
                return line.strip().split("=", 1)[1]
    raise AssertionError("WEBHOOK_CRON_SECRET not found")


def test_unsubscribe_wrong_token_rejected():
    with httpx.Client(timeout=30) as client:
        resp = client.get(
            f"{BASE_URL}/api/unsubscribe",
            params={"email": "tscheck-unsub-wrong@example.com", "token": "deadbeef"},
        )
        assert resp.status_code == 400
        assert resp.json() == {"detail": "Invalid unsubscribe link"}


def test_unsubscribe_correct_token_then_idempotent():
    secret = _load_secret()
    unique = uuid.uuid4().hex[:10]
    email = f"tscheck-unsub-{unique}@example.com"
    token = hmac.new(secret.encode(), email.lower().encode(), hashlib.sha256).hexdigest()[:32]

    with httpx.Client(timeout=30) as client:
        sub = client.post(f"{BASE_URL}/api/subscribe", json={"email": email, "cadence": "daily"})
        assert sub.status_code == 200

        first = client.get(f"{BASE_URL}/api/unsubscribe", params={"email": email, "token": token})
        assert first.status_code == 200
        assert "Unsubscribed" in first.json().get("message", "")

        second = client.get(f"{BASE_URL}/api/unsubscribe", params={"email": email, "token": token})
        assert second.status_code == 200
        assert "already unsubscribed" in second.json().get("message", "").lower()
