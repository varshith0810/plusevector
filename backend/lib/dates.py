"""Server-side time anchoring. All datetimes are naive UTC (Mongo-friendly)."""
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def to_iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


def hours_since(dt: datetime) -> float:
    return max(0.0, (utcnow() - dt).total_seconds() / 3600.0)
