"""MongoDB Atlas database connection for PulseVector."""
import os

from dotenv import load_dotenv
from pymongo import AsyncMongoClient

load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI") or os.environ.get(
    "MONGO_URL", "mongodb://localhost:27017"
)
DB_NAME = os.environ.get("DB_NAME", "pulsevector")

_client_kwargs = {
    "serverSelectionTimeoutMS": int(
        os.environ.get("DB_SERVER_SELECTION_TIMEOUT_MS", "5000")
    ),
    "connectTimeoutMS": int(os.environ.get("DB_CONNECT_TIMEOUT_MS", "5000")),
    "socketTimeoutMS": int(os.environ.get("DB_SOCKET_TIMEOUT_MS", "10000")),
}

_client = AsyncMongoClient(MONGODB_URI, **_client_kwargs)
db = _client[DB_NAME]

trends_col = db.trends
raw_items_col = db.raw_items
meta_cache_col = db.trend_meta
runs_col = db.pipeline_runs
history_col = db.score_history
subscribers_col = db.subscribers
digest_runs_col = db.digest_runs
