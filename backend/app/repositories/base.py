"""Shared base. Every owned record is queried with the owner's ID, here and nowhere else."""
from pymongo.database import Database


class Repository:
    collection: str

    def __init__(self, db: Database):
        self.col = db[self.collection]

    def delete_all_for_user(self, user_id) -> None:
        self.col.delete_many({"user_id": user_id})
