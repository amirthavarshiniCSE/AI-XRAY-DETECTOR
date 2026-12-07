"""Analyses and their reviews."""
from pymongo import DESCENDING

from .base import Repository


class PredictionRepository(Repository):
    collection = "predictions"

    def insert(self, doc: dict) -> None:
        self.col.insert_one(doc)

    def get(self, user_id, report_id: str) -> dict | None:
        return self.col.find_one({"user_id": user_id, "report_id": report_id})

    def page(self, user_id, patient_id: str | None, review_status: str | None,
             skip: int, limit: int) -> tuple[list[dict], int]:
        query: dict = {"user_id": user_id}
        if patient_id:
            query["patient_id"] = patient_id
        if review_status == "pending":
            query["review"] = None
        elif review_status:
            query["review.status"] = review_status
        cursor = self.col.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)
        return list(cursor), self.col.count_documents(query)

    def all_for_user(self, user_id, fields: dict):
        return self.col.find({"user_id": user_id}, fields)

    def report_ids_for_patient(self, user_id, patient_id: str) -> list[str]:
        cursor = self.col.find({"user_id": user_id, "patient_id": patient_id}, {"report_id": 1})
        return [r["report_id"] for r in cursor]

    def set_review(self, user_id, report_id: str, review: dict) -> None:
        self.col.update_one({"user_id": user_id, "report_id": report_id}, {"$set": {"review": review}})

    def delete(self, user_id, report_id: str) -> None:
        self.col.delete_one({"user_id": user_id, "report_id": report_id})

    def delete_for_patient(self, user_id, patient_id: str) -> None:
        self.col.delete_many({"user_id": user_id, "patient_id": patient_id})
