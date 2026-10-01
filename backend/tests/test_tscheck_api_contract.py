"""
Criterion: API contract and error handling across core endpoints.
"""
import httpx


def test_health_endpoint(api_base):
    resp = httpx.get(f"{api_base}/api/health", timeout=30)
    assert resp.status_code == 200, f"GET /api/health -> {resp.status_code}: {resp.text[:300]}"


def test_trends_feed_status_contract(api_base):
    for path in ("/api/trends", "/api/feed", "/api/status"):
        resp = httpx.get(f"{api_base}{path}", timeout=30)
        assert resp.status_code == 200, f"GET {path} -> {resp.status_code}: {resp.text[:300]}"


def test_trend_404_no_stack_trace(api_base):
    resp = httpx.get(f"{api_base}/api/trends/does-not-exist", timeout=30)
    assert resp.status_code == 404
    body = resp.json()
    assert body == {"detail": "Trend not found"}
    assert "Traceback" not in resp.text
