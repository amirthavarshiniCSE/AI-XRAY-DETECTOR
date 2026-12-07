"""Indexes for every collection."""
from pymongo import ASCENDING, DESCENDING
from pymongo.database import Database


def ensure_indexes(db: Database) -> None:
    db.users.create_index("email", unique=True)
    db.patients.create_index([("user_id", ASCENDING), ("patient_id", ASCENDING)], unique=True)
    db.predictions.create_index("report_id", unique=True)
    db.predictions.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    db.predictions.create_index([("user_id", ASCENDING), ("patient_id", ASCENDING)])
    db.audit_log.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
