import asyncio
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import APIRouter, FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from lib.db import history_col, raw_items_col, runs_col, subscribers_col, trends_col  # noqa: E402
from models.models import PLATFORMS  # noqa: E402
from routers import digest, pipeline, refresh, subscribers, trends  # noqa: E402

api_router = APIRouter(prefix="/api")
api_router.include_router(trends.router)
api_router.include_router(refresh.router)
api_router.include_router(subscribers.router)
api_router.include_router(digest.router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await trends_col.create_index("id", unique=True)
    await trends_col.create_index([("combined_score", -1)])
    await trends_col.create_index([("first_detected_at", -1)])
    await raw_items_col.create_index([("platform", 1), ("external_id", 1)], unique=True)
    await runs_col.create_index([("run_at", -1)])
    await history_col.create_index([("trend_id", 1), ("run_at", -1)])
    await history_col.create_index([("trend_id", 1), ("run_at", 1)], unique=True)
    await subscribers_col.create_index("email", unique=True)

    enable_scheduler = os.environ.get("ENABLE_INTERNAL_SCHEDULER", "true").lower() == "true"
    run_bootstrap = os.environ.get("RUN_BOOTSTRAP", "true").lower() == "true"

    task = None
    if enable_scheduler:
        async def scheduler() -> None:
            interval = int(os.environ.get("AUTO_INTERVAL_SECONDS", "600"))
            while True:
                await asyncio.sleep(interval)
                try:
                    await pipeline.run_pipeline()
                except Exception:  # noqa: BLE001 — scheduler must never die
                    pipeline.log("Scheduler run failed (see backend logs)")

        task = asyncio.create_task(scheduler())

    # Production can disable both the local loop and bootstrap and let
    # EventBridge Scheduler invoke backend/lambda_scheduler.py instead.
    if run_bootstrap and await trends_col.count_documents({}) == 0:
        asyncio.create_task(pipeline.run_pipeline())

    yield

    if task:
        task.cancel()


app = FastAPI(title="PulseVector — Emerging AI & Tech Signals Radar", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.environ.get("CORS_ORIGINS", "*").split(",")],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.get("/api/health")
async def health() -> dict:
    return {"ok": True, "sources": PLATFORMS}
