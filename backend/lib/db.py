from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "pulsevector")

_client = AsyncIOMotorClient(MONGO_URL)
db = _client[DB_NAME]

trends_col = db.trends
raw_items_col = db.raw_items
meta_cache_col = db.trend_meta
runs_col = db.pipeline_runs
history_col = db.score_history
subscribers_col = db.subscribers
digest_runs_col = db.digest_runs
