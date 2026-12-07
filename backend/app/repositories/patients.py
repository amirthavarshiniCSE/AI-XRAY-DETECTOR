"""Patient records."""
import re

from pymongo import DESCENDING

from .base import Repository


class PatientRepository(Repository):
    collection = "patients"

    def insert(self, doc: dict) -> None:
        self.col.insert_one(doc)

    def get(self, user_id, patient_id: str) -> dict | None:
        return self.col.find_one({"user_id": user_id, "patient_id": patient_id})

    def search(self, user_id, text: str, skip: int, limit: int) -> tuple[list[dict], int]:
        query: dict = {"user_id": user_id}
        if text:
            pattern = {"$regex": re.escape(text), "$options": "i"}  # literal match, never a user regex
            query["$or"] = [{"name": pattern}, {"patient_id": pattern}]
        cursor = self.col.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)
        return list(cursor), self.col.count_documents(query)

    def update(self, user_id, patient_id: str, changes: dict) -> None:
        self.col.update_one({"user_id": user_id, "patient_id": patient_id}, {"$set": changes})

    def delete(self, user_id, patient_id: str) -> None:
        self.col.delete_one({"user_id": user_id, "patient_id": patient_id})
