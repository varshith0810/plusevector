import uuid

import httpx

BASE_URL = "http://localhost:8001"


def test_subscribe_valid_email_persists_subscriber():
    unique = uuid.uuid4().hex[:10]
    email = f"tscheck-sub-{unique}@example.com"
    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"{BASE_URL}/api/subscribe",
            json={"email": email, "cadence": "weekly"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body.get("ok") is True
        assert body.get("cadence") == "weekly"

        # cleanup via unsubscribe using the same mechanism the app exposes
        # (token computed the same way the app would, to leave no residue)
        import hashlib
        import hmac
        import os

        secret = None
        env_path = "/app/backend/.env"
        with open(env_path) as f:
            for line in f:
                if line.startswith("WEBHOOK_CRON_SECRET="):
                    secret = line.strip().split("=", 1)[1]
                    break
        assert secret, "WEBHOOK_CRON_SECRET not found in backend/.env"
        token = hmac.new(
            secret.encode(), email.lower().encode(), hashlib.sha256
        ).hexdigest()[:32]
        unsub = client.get(
            f"{BASE_URL}/api/unsubscribe", params={"email": email, "token": token}
        )
        assert unsub.status_code == 200


def test_subscribe_invalid_email_rejected_422():
    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"{BASE_URL}/api/subscribe",
            json={"email": "not-an-email", "cadence": "daily"},
        )
        assert resp.status_code == 422
