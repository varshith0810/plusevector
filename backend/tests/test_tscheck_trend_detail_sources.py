"""
Criterion: Every listed trend shows title, summary, a 'Why it's trending'
explanation, and source links with external http(s) URLs.
"""
import httpx


def test_trend_detail_has_why_trending_and_source_links(api_base):
    resp = httpx.get(f"{api_base}/api/trends", timeout=30)
    assert resp.status_code == 200
    data = resp.json()
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    assert len(items) > 0
    trend_id = items[0]["id"]

    detail_resp = httpx.get(f"{api_base}/api/trends/{trend_id}", timeout=30)
    assert detail_resp.status_code == 200, (
        f"GET /api/trends/{trend_id} -> {detail_resp.status_code}: {detail_resp.text[:300]}"
    )
    detail = detail_resp.json()

    assert detail.get("title")
    assert detail.get("summary")
    assert detail.get("why_trending")
    sources = detail.get("sources") or []
    assert len(sources) >= 1, "expected at least one source"
    for src in sources:
        url = src.get("url", "")
        assert url.startswith("http://") or url.startswith("https://"), (
            f"source url not external http(s): {url}"
        )


def test_trend_not_found_returns_404_clean(api_base):
    resp = httpx.get(f"{api_base}/api/trends/does-not-exist", timeout=30)
    assert resp.status_code == 404
    body = resp.json()
    assert body == {"detail": "Trend not found"}, f"unexpected body: {body}"
