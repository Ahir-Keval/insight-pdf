from pymongo import MongoClient

from core.config import settings


conn = MongoClient(settings.MONGO_URI)

database = conn[settings.DATABASE_NAME]

documents_collection = database[settings.COLLECTION_NAME]
users_collection = database["users"]

# Ensure email is unique
users_collection.create_index("email", unique=True)