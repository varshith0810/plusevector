"""Authenticated pipeline control API."""
import asyncio

from fastapi import APIRouter, Header, Request

from lib.auth import require_bearer_secret
from lib.rate_limit import enforce_rate_limit
from models.models import PipelineStatus, RefreshResponse
from routers import pipeline

router = APIRouter()


@router.post("/admin/refresh", response_model=RefreshResponse)
async def refresh(
    request: Request,
    authorization: str | None = Header(default=None),
) -> RefreshResponse:
    require_bearer_secret(authorization, env_name="ADMIN_REFRESH_TOKEN", missing_status=503)
    enforce_rate_limit(request, name="admin-refresh", limit=2, window_seconds=600)
    if pipeline.is_running():
        return RefreshResponse(started=False, message="Pipeline is already running")
    asyncio.create_task(pipeline.run_pipeline())
    return RefreshResponse(started=True, message="Pipeline run started — ingesting all sources")


@router.get("/status", response_model=PipelineStatus)
async def status() -> PipelineStatus:
    return PipelineStatus(**await pipeline.get_status())
