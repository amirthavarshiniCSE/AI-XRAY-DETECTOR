"""MongoDB connection."""
from pymongo import MongoClient
from pymongo.database import Database

from .indexes import ensure_indexes


def connect(uri: str, name: str) -> tuple[MongoClient, Database]:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000, tz_aware=True)
    client.admin.command("ping")  # fail at startup, not on the first request
    db = client[name]
    ensure_indexes(db)
    return client, db
