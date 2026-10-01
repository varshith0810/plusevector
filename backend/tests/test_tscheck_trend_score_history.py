import httpx

BASE_URL = "http://localhost:8001"


def test_trend_history_returns_ordered_points_with_deltas():
    with httpx.Client(timeout=30) as client:
        trends_resp = client.get(f"{BASE_URL}/api/trends")
        assert trends_resp.status_code == 200
        items = trends_resp.json()["items"]
        assert len(items) > 0
        trend_id = items[0]["id"]

        resp = client.get(f"{BASE_URL}/api/trends/{trend_id}/history")
        assert resp.status_code == 200
        data = resp.json()
        assert "points" in data
        assert "delta_combined" in data
        assert "delta_window_hours" in data

        points = data["points"]
        if len(points) >= 2:
            # oldest-first ordering
            run_ats = [p["run_at"] for p in points]
            assert run_ats == sorted(run_ats)
        for p in points:
            for key in [
                "run_at",
                "earliness_score",
                "momentum_score",
                "combined_score",
                "mention_count",
                "total_engagement",
            ]:
                assert key in p, f"missing {key} in history point"


def test_trend_history_unknown_id_returns_404():
    with httpx.Client(timeout=30) as client:
        resp = client.get(f"{BASE_URL}/api/trends/unknown-id/history")
        assert resp.status_code == 404
        assert resp.json() == {"detail": "Trend not found"}
