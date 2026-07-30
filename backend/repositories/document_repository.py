from bson import ObjectId

from db.db import documents_collection
from schemas.serializer import document_Entity, documentsEntity


class DocumentRepository:

    def get_all_documents(self, skip: int, limit: int, user_id: str) -> list:
        documents = documents_collection.find({"user_id": user_id}).sort("_id",-1).skip(skip).limit(limit)
        return documentsEntity(documents)

    def get_document_by_id(self, document_id: str, user_id: str) -> dict | None:
        document = documents_collection.find_one(
            {"_id": ObjectId(document_id), "user_id": user_id}
        )

        if document:
            return document_Entity(document)

        return None

    def create_document(self, document_data: dict):
        result = documents_collection.insert_one(document_data)

        document = documents_collection.find_one(
            {"_id": result.inserted_id}
        )

        return document_Entity(document)

    def update_document(self, document_id: str, update_data: dict):
        obj_id = ObjectId(document_id)

        result = documents_collection.update_one(
            {"_id": obj_id},
            {"$set": update_data},
        )

        if result.matched_count == 0:
            return None

        document = documents_collection.find_one(
            {"_id": obj_id}
        )

        return document_Entity(document)

    def delete_document(self, document_id: str) -> int:
        result = documents_collection.delete_one(
            {"_id": ObjectId(document_id)}
        )

        return result.deleted_count