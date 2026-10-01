"""Public trend API. All routes are anonymous-readable (PRD: dashboard loads
without login). Serves only data that exists in the processed trend store."""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from lib.db import trends_col
from models.models import Trend, TrendListResponse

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
