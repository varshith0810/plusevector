"""Pipeline control API: manual refresh trigger + live status."""
import asyncio

from fastapi import APIRouter

from models.models import PipelineStatus, RefreshResponse
from routers import pipeline

router = APIRouter()


@router.post("/refresh", response_model=RefreshResponse)
async def refresh() -> RefreshResponse:
    if pipeline.is_running():
        return RefreshResponse(started=False, message="Pipeline is already running")
    asyncio.create_task(pipeline.run_pipeline())
    return RefreshResponse(started=True, message="Pipeline run started — ingesting all sources")


@router.get("/status", response_model=PipelineStatus)
async def status() -> PipelineStatus:
    return PipelineStatus(**await pipeline.get_status())
