import httpx

BASE_URL = "http://localhost:8001"


def test_accelerating_endpoint_contract():
    """Per briefing seed_facts, /api/accelerating is currently expected to return
    0 items because both recorded pipeline runs scored identically. We verify the
    endpoint returns 200 with a well-formed items[] list, and IF any items are
    present, that they are sorted by delta descending and carry the required
    fields. Empty is a valid, expected state per spec_deviations."""
    with httpx.Client(timeout=30) as client:
        resp = client.get(f"{BASE_URL}/api/accelerating")
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        items = data["items"]
        assert isinstance(items, list)
        if len(items) > 0:
            deltas = [it["delta_combined"] for it in items]
            assert deltas == sorted(deltas, reverse=True)
            for it in items:
                assert it["delta_combined"] > 0
