from bson import ObjectId
from db.db import users_collection


class UserRepository:

    def get_by_email(self, email: str) -> dict | None:
        user = users_collection.find_one({"email": email})
        if user:
            return self._serialize(user)
        return None

    def get_by_id(self, user_id: str) -> dict | None:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
        if user:
            return self._serialize(user)
        return None

    def create_user(self, name: str, email: str, hashed_password: str) -> dict:
        result = users_collection.insert_one({
            "name": name,
            "email": email,
            "password": hashed_password,
        })
        user = users_collection.find_one({"_id": result.inserted_id})
        return self._serialize(user)

    def _serialize(self, user: dict) -> dict:
        return {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "password": user.get("password", ""),
        }
