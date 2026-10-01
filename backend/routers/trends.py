"""Public trend API. All routes are anonymous-readable (PRD: dashboard loads
without login). Serves only data that exists in the processed trend store."""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from lib.db import history_col, trends_col
from models.models import (
    AcceleratingResponse,
    AcceleratingTrend,
    ScorePoint,
    Trend,
    TrendHistory,
    TrendListResponse,
)

router = APIRouter()

SORT_KEYS_RANKED = [("combined_score", -1), ("first_detected_at", 1), ("title", 1)]
SORT_KEYS_FEED = [("first_detected_at", -1), ("last_seen_at", -1), ("combined_score", -1)]

VALID_SOURCES = ("reddit", "x", "huggingface", "github", "arxiv")


def _to_trend(doc: dict) -> Trend:
    doc.pop("_id", None)
    doc.pop("seen_external_ids", None)
    return Trend(**doc)


@router.get("/trends", response_model=TrendListResponse)
async def list_trends(
    limit: int = Query(default=25, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    source: Optional[str] = None,
) -> TrendListResponse:
    query = {"source_platforms": source} if source in VALID_SOURCES else {}
    total = await trends_col.count_documents(query)
    docs = await trends_col.find(query, {"_id": 0}).sort(SORT_KEYS_RANKED).skip(offset).limit(limit).to_list(length=limit)
    return TrendListResponse(items=[_to_trend(d) for d in docs], total=total)


@router.get("/trends/{trend_id}", response_model=Trend)
async def get_trend(trend_id: str) -> Trend:
    doc = await trends_col.find_one({"id": trend_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Trend not found")
    return _to_trend(doc)


@router.get("/feed", response_model=TrendListResponse)
async def list_feed(
    limit: int = Query(default=30, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    source: Optional[str] = None,
) -> TrendListResponse:
    """Newly detected trends, newest first (PRD AC7)."""
    query = {"source_platforms": source} if source in VALID_SOURCES else {}
    total = await trends_col.count_documents(query)
    docs = await trends_col.find(query, {"_id": 0}).sort(SORT_KEYS_FEED).skip(offset).limit(limit).to_list(length=limit)
    return TrendListResponse(items=[_to_trend(d) for d in docs], total=total)


def _to_points(docs: list[dict]) -> list[ScorePoint]:
    return [
        ScorePoint(
            run_at=d["run_at"],
            earliness_score=d.get("earliness_score", 0.0),
            momentum_score=d.get("momentum_score", 0.0),
            combined_score=d.get("combined_score", 0.0),
            mention_count=d.get("mention_count", 0),
            total_engagement=d.get("total_engagement", 0),
        )
        for d in docs
    ]


def _delta(points: list[ScorePoint]) -> tuple[float, float]:
    """Change in combined score across the recorded window."""
    if len(points) < 2:
        return 0.0, 0.0
    first, last = points[0], points[-1]
    hours = max(0.0, (last.run_at - first.run_at).total_seconds() / 3600.0)
    return round(last.combined_score - first.combined_score, 1), round(hours, 2)


@router.get("/trends/{trend_id}/history", response_model=TrendHistory)
async def trend_history(
    trend_id: str,
    limit: int = Query(default=48, ge=2, le=200),
) -> TrendHistory:
    """Score evolution for one trend, oldest point first."""
    trend = await trends_col.find_one({"id": trend_id}, {"_id": 0, "title": 1})
    if not trend:
        raise HTTPException(status_code=404, detail="Trend not found")
    docs = await history_col.find({"trend_id": trend_id}, {"_id": 0}).sort("run_at", -1).limit(limit).to_list(limit)
    points = _to_points(list(reversed(docs)))
    delta, window = _delta(points)
    return TrendHistory(
        trend_id=trend_id,
        title=trend.get("title", ""),
        points=points,
        delta_combined=delta,
        delta_window_hours=window,
    )


@router.get("/accelerating", response_model=AcceleratingResponse)
async def accelerating(limit: int = Query(default=5, ge=1, le=20)) -> AcceleratingResponse:
    """Trends whose combined score rose the most across their recorded history."""
    candidates = await trends_col.find({}, {"_id": 0}).sort(SORT_KEYS_RANKED).limit(40).to_list(40)
    rows: list[AcceleratingTrend] = []
    for doc in candidates:
        docs = await history_col.find({"trend_id": doc["id"]}, {"_id": 0}).sort("run_at", -1).limit(24).to_list(24)
        if len(docs) < 2:
            continue
        points = _to_points(list(reversed(docs)))
        delta, window = _delta(points)
        if delta <= 0:
            continue
        rows.append(
            AcceleratingTrend(
                id=doc["id"],
                title=doc.get("title", ""),
                category=doc.get("category", "AI & Technology"),
                combined_score=points[-1].combined_score,
                previous_combined=points[0].combined_score,
                delta_combined=delta,
                delta_window_hours=window,
                source_platforms=doc.get("source_platforms", []),
                points=points,
            )
        )
    rows.sort(key=lambda r: (-r.delta_combined, r.title))
    return AcceleratingResponse(items=rows[:limit])
