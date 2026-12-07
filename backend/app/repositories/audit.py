"""Append-only activity trail."""
from pymongo import DESCENDING

from .base import Repository


class AuditRepository(Repository):
    collection = "audit_log"

    def insert(self, entry: dict) -> None:
        self.col.insert_one(entry)

    def page(self, user_id, skip: int, limit: int) -> tuple[list[dict], int]:
        query = {"user_id": user_id}
        cursor = self.col.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)
        return list(cursor), self.col.count_documents(query)
