"""
Criterion: Feed view shows newly detected trends, newest first.
GET /api/feed returns items whose first_detected_at values are in
descending order.
"""
import httpx
from datetime import datetime


def _parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def test_feed_newest_first(api_base):
    resp = httpx.get(f"{api_base}/api/feed", timeout=30)
    assert resp.status_code == 200, f"GET /api/feed -> {resp.status_code}: {resp.text[:300]}"
    data = resp.json()
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    assert isinstance(items, list) and len(items) > 0, "expected non-empty feed"

    timestamps = [_parse(it["first_detected_at"]) for it in items]
    assert timestamps == sorted(timestamps, reverse=True), (
        f"first_detected_at not descending: {[t.isoformat() for t in timestamps[:10]]}"
    )
