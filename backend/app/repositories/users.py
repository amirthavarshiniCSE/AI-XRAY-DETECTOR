"""User accounts."""
from .base import Repository


class UserRepository(Repository):
    collection = "users"

    def insert(self, user: dict) -> dict:
        user["_id"] = self.col.insert_one(user).inserted_id
        return user

    def by_email(self, email: str) -> dict | None:
        return self.col.find_one({"email": email})

    def by_id(self, user_id) -> dict | None:
        return self.col.find_one({"_id": user_id})

    def update(self, user_id, changes: dict) -> None:
        self.col.update_one({"_id": user_id}, {"$set": changes})

    def revoke_tokens(self, user_id) -> None:
        self.col.update_one({"_id": user_id}, {"$inc": {"token_version": 1}})

    def delete(self, user_id) -> None:
        self.col.delete_one({"_id": user_id})
