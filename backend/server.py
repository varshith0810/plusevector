import asyncio
import logging
import os
from contextlib import asynccontextmanager, suppress

from dotenv import load_dotenv

load_dotenv()

from fastapi import APIRouter, FastAPI, HTTPException, Request  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402

from lib.db import db, digest_runs_col, history_col, raw_items_col, runs_col, subscribers_col, trends_col  # noqa: E402
from routers import digest, pipeline, refresh, subscribers, trends  # noqa: E402

logger = logging.getLogger(__name__)

api_router = APIRouter(prefix="/api")
api_router.include_router(trends.router)
api_router.include_router(refresh.router)
api_router.include_router(subscribers.router)
api_router.include_router(digest.router)

ENVIRONMENT = os.environ.get("ENVIRONMENT", "development").lower()
ENABLE_API_DOCS = os.environ.get("ENABLE_API_DOCS", "false").lower() == "true"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip() and origin.strip() != "*"
]


def validate_production_config() -> None:
    """Fail fast when required production configuration is missing."""
    if ENVIRONMENT != "production":
        return

    required = [
        "AWS_REGION",
        "BEDROCK_MODEL_ID",
        "MONGODB_URI",
        "DB_NAME",
        "EMAIL_FROM",
        "PUBLIC_APP_URL",
        "CORS_ORIGINS",
        "ADMIN_REFRESH_TOKEN",
        "CRON_SECRET",
        "UNSUBSCRIBE_SECRET",
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
    ]
    missing = [key for key in required if not os.environ.get(key, "").strip()]
    if missing:
        raise RuntimeError(
            "Missing required production configuration: " + ", ".join(missing)
        )

    if any(origin == "*" for origin in CORS_ORIGINS):
        raise RuntimeError("Wildcard CORS origins are not allowed in production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_production_config()

    await trends_col.create_index("id", unique=True)
    await trends_col.create_index([("combined_score", -1)])
    await trends_col.create_index([("first_detected_at", -1)])
    await raw_items_col.create_index([("platform", 1), ("external_id", 1)], unique=True)
    await runs_col.create_index([("run_at", -1)])
    await history_col.create_index([("trend_id", 1), ("run_at", -1)])
    await history_col.create_index([("trend_id", 1), ("run_at", 1)], unique=True)
    await subscribers_col.create_index("email", unique=True)
    await digest_runs_col.create_index("run_id", unique=True)

    tasks: set[asyncio.Task] = set()

    def track(coro):
        task = asyncio.create_task(coro)
        tasks.add(task)
        task.add_done_callback(tasks.discard)
        return task

    enable_scheduler = os.environ.get("ENABLE_INTERNAL_SCHEDULER", "true").lower() == "true"
    run_bootstrap = os.environ.get("RUN_BOOTSTRAP", "true").lower() == "true"

    if enable_scheduler:
        async def scheduler() -> None:
            interval = int(os.environ.get("AUTO_INTERVAL_SECONDS", "600"))
            while True:
                await asyncio.sleep(interval)
                try:
                    await pipeline.run_pipeline()
                except Exception:  # noqa: BLE001 — scheduler must never die
                    pipeline.log("Scheduler run failed (see backend logs)")

        track(scheduler())

    if run_bootstrap and await trends_col.count_documents({}) == 0:
        track(pipeline.run_pipeline())

    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)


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
    response.headers["Cache-Control"] = (
        "no-store"
        if request.url.path.startswith("/api/")
        else "public, max-age=0, must-revalidate"
    )
    if ENVIRONMENT == "production":
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Never expose internal exception details to API callers."""
    logger.exception("Unhandled application error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


app.include_router(api_router)


@app.get("/api/health")
async def health() -> dict:
    return {"ok": True}


@app.get("/api/ready")
async def ready() -> dict:
    try:
        await db.command("ping")
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Service dependencies are unavailable",
        )
    return {"ok": True}
