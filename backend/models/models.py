from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

PLATFORMS = ["reddit", "x", "huggingface", "github", "arxiv"]

PLATFORM_LABELS = {
    "reddit": "Reddit",
    "x": "X",
    "huggingface": "Hugging Face",
    "github": "GitHub",
    "arxiv": "arXiv",
}


class SourceRef(BaseModel):
    platform: str
    title: str
    url: str
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    engagement: int = 0
    snippet: str = ""
    external_id: str = ""


class EnrichmentMeta(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    category: Literal[
        "LLM & Reasoning",
        "Agents & Tooling",
        "Open Models",
        "Hardware & Infra",
        "Research",
        "Developer Tools",
        "AI Policy & Society",
        "AI & Technology",
    ]
    summary: str = Field(min_length=1, max_length=260)
    why_trending: str = Field(min_length=1, max_length=560)


class Trend(BaseModel):
    id: str
    title: str
    summary: str
    why_trending: str
    category: str = "AI & Technology"
    keywords: list[str] = []
    earliness_score: float
    momentum_score: float
    combined_score: float
    mention_count: int = 0
    total_engagement: int = 0
    source_platforms: list[str] = []
    sources: list[SourceRef] = []
    first_detected_at: datetime
    last_seen_at: datetime
    latest_item_at: Optional[datetime] = None


class TrendListResponse(BaseModel):
    items: list[Trend]
    total: int


class SourceStatus(BaseModel):
    platform: str
    label: str
    ok: bool = False
    configured: bool = True
    items_ingested: int = 0
    error: Optional[str] = None
    last_ingested_at: Optional[datetime] = None


class RefreshResponse(BaseModel):
    started: bool
    message: str


class PipelineStatus(BaseModel):
    running: bool
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    auto_interval_seconds: int
    trend_count: int
    item_count: int
    sources: list[SourceStatus] = []
    last_log: list[str] = []


class RunRecord(BaseModel):
    run_at: datetime
    duration_seconds: float
    items_ingested: int
    trends_upserted: int
    llm_enriched: int
    sources: list[SourceStatus]
    log: list[str] = []


# ------------------------------------------------------------ trend history

class ScorePoint(BaseModel):
    run_at: datetime
    earliness_score: float
    momentum_score: float
    combined_score: float
    mention_count: int = 0
    total_engagement: int = 0


class TrendHistory(BaseModel):
    trend_id: str
    title: str
    points: list[ScorePoint] = []
    delta_combined: float = 0.0
    delta_window_hours: float = 0.0


class AcceleratingTrend(BaseModel):
    id: str
    title: str
    category: str
    combined_score: float
    previous_combined: float
    delta_combined: float
    delta_window_hours: float
    source_platforms: list[str] = []
    points: list[ScorePoint] = []


class AcceleratingResponse(BaseModel):
    items: list[AcceleratingTrend]


# ------------------------------------------------------------ email digest

Cadence = Literal["daily", "weekly"]


class SubscribeRequest(BaseModel):
    email: EmailStr
    cadence: Cadence = "daily"


class Subscriber(BaseModel):
    email: EmailStr
    cadence: Cadence
    confirmed: bool = True
    created_at: datetime


class SubscribeResponse(BaseModel):
    ok: bool
    message: str
    cadence: Cadence


class UnsubscribeResponse(BaseModel):
    ok: bool
    message: str


class DigestResult(BaseModel):
    accepted: bool
    cadence: Cadence
    recipients: int
    message: str
