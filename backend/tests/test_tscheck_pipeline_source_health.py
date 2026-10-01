"""
Criterion: Pipeline console reports per-source ingestion health honestly.
huggingface/github/arxiv show ok with non-zero item counts; reddit and x
are expected to show errors in this environment (datacenter IP block / no
API token) - not bugs.
"""
import httpx

EXPECTED_PLATFORMS = {"reddit", "x", "huggingface", "github", "arxiv"}


def test_status_reports_all_source_health(api_base):
    resp = httpx.get(f"{api_base}/api/status", timeout=30)
    assert resp.status_code == 200, f"GET /api/status -> {resp.status_code}: {resp.text[:300]}"
    data = resp.json()
    sources = data.get("sources")
    assert isinstance(sources, list), "expected 'sources' list in status payload"

    by_platform = {s["platform"]: s for s in sources}
    assert EXPECTED_PLATFORMS.issubset(by_platform.keys()), (
        f"missing platforms: {EXPECTED_PLATFORMS - by_platform.keys()}"
    )

    for platform in ("huggingface", "github", "arxiv"):
        s = by_platform[platform]
        assert s.get("ok") is True, f"{platform} expected ok=True, got {s}"
        assert s.get("items_ingested", 0) > 0, f"{platform} expected non-zero items, got {s}"

    # reddit/x are allowed (expected) to be non-ok in this environment
    assert by_platform["reddit"].get("ok") is False
    assert by_platform["x"].get("ok") is False
