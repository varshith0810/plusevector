import asyncio
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import APIRouter, FastAPI, HTTPException  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from lib.db import db, digest_runs_col, history_col, raw_items_col, runs_col, subscribers_col, trends_col  # noqa: E402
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
    await digest_runs_col.create_index("run_id", unique=True)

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

    if run_bootstrap and await trends_col.count_documents({}) == 0:
        asyncio.create_task(pipeline.run_pipeline())

    yield

    if task:
        task.cancel()


ENVIRONMENT = os.environ.get("ENVIRONMENT", "development").lower()
ENABLE_API_DOCS = os.environ.get("ENABLE_API_DOCS", "false").lower() == "true"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip() and origin.strip() != "*"
]

app = FastAPI(
    title="PulseVector — Emerging AI & Tech Signals Radar",
    docs_url="/docs" if ENABLE_API_DOCS else None,
    redoc_url="/redoc" if ENABLE_API_DOCS else None,
    openapi_url="/openapi.json" if ENABLE_API_DOCS else None,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization", "X-Webhook-Id"],
)

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cross-Origin-Resource-Policy"] = "same-site"
    response.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/") else "public, max-age=0, must-revalidate"
    if ENVIRONMENT == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

app.include_router(api_router)

@app.get("/api/health")
async def health() -> dict:
    return {"ok": True}

@app.get("/api/ready")
async def ready() -> dict:
    try:
        await db.command("ping")
    except Exception:
        raise HTTPException(status_code=503, detail="Service dependencies are unavailable")
    return {"ok": True}
