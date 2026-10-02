"""Small process-local rate limiter for public abuse-sensitive endpoints.

This is defense-in-depth for the current single-instance Render deployment.
For multi-instance production, enforce equivalent limits at the edge as well.
"""
import time
from collections import OrderedDict, deque
from threading import Lock

from fastapi import HTTPException, Request

_BUCKETS: OrderedDict[str, deque[float]] = OrderedDict()
_MAX_KEYS = 10_000
_LOCK = Lock()


def _client_key(request: Request) -> str:
    # Use the socket peer address rather than trusting a user-supplied
    # X-Forwarded-For header. Render's edge already handles TLS/proxying.
    return request.client.host if request.client else "unknown"


def enforce_rate_limit(
    request: Request,
    *,
    name: str,
    limit: int,
    window_seconds: int,
) -> None:
    now = time.monotonic()
    key = f"{name}:{_client_key(request)}"
    with _LOCK:
        bucket = _BUCKETS.setdefault(key, deque())
        _BUCKETS.move_to_end(key)
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": str(max(1, window_seconds))},
            )
        bucket.append(now)
        if len(_BUCKETS) > _MAX_KEYS:
            _BUCKETS.popitem(last=False)


def enforce_email_rate_limit(
    request: Request,
    *,
    email: str,
    limit: int = 3,
    window_seconds: int = 3600,
) -> None:
    now = time.monotonic()
    ip_key = _client_key(request)
    key = f"subscribe-email:{ip_key}:{email.lower()}"
    with _LOCK:
        bucket = _BUCKETS.setdefault(key, deque())
        _BUCKETS.move_to_end(key)
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=429,
                detail="Too many subscription attempts for this address.",
                headers={"Retry-After": str(max(1, window_seconds))},
            )
        bucket.append(now)
        if len(_BUCKETS) > _MAX_KEYS:
            _BUCKETS.popitem(last=False)
