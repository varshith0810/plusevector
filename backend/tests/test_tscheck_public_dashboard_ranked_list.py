"""
Criterion: Public dashboard loads with no login and shows a ranked list of
AI/tech trends. Combined scores are non-increasing down the list.
"""
import httpx


def test_trends_list_ranked_no_auth(api_base):
    resp = httpx.get(f"{api_base}/api/trends", timeout=30)
    assert resp.status_code == 200, f"GET /api/trends -> {resp.status_code}: {resp.text[:300]}"
    data = resp.json()
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    assert isinstance(items, list) and len(items) > 0, "expected non-empty trends list"

    scores = [t["combined_score"] for t in items]
    assert scores == sorted(scores, reverse=True), (
        f"combined_score not non-increasing: {scores[:10]}"
    )

    first = items[0]
    for field in ("id", "title", "summary", "combined_score", "sources"):
        assert field in first, f"missing field {field} in trend item"
