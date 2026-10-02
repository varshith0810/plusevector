"""Database connection for local MongoDB or Amazon DocumentDB.

DocumentDB is MongoDB-compatible, so the application data model remains a
document model while the deployment can stay AWS-native.
"""
import os

from dotenv import load_dotenv
from pymongo import AsyncMongoClient

load_dotenv()

DOCDB_URI = os.environ.get("DOCDB_URI") or os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "pulsevector")
DOCDB_CA_FILE = os.environ.get("DOCDB_CA_FILE")

_client_kwargs = {
    "serverSelectionTimeoutMS": int(os.environ.get("DB_SERVER_SELECTION_TIMEOUT_MS", "10000")),
    # Amazon DocumentDB recommends disabling retryable writes.
    "retryWrites": False,
}
if DOCDB_CA_FILE:
    _client_kwargs["tls"] = True
    _client_kwargs["tlsCAFile"] = DOCDB_CA_FILE

_client = AsyncMongoClient(DOCDB_URI, **_client_kwargs)
db = _client[DB_NAME]

trends_col = db.trends
raw_items_col = db.raw_items
meta_cache_col = db.trend_meta
runs_col = db.pipeline_runs
history_col = db.score_history
subscribers_col = db.subscribers
digest_runs_col = db.digest_runs
