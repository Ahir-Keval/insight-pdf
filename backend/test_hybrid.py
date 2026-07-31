from pymongo import MongoClient
from bson import ObjectId
import re

client = MongoClient("mongodb://localhost:27017/")
db = client["insight_pdf"] # I need to check the actual DB name
# Let's find the DB name
