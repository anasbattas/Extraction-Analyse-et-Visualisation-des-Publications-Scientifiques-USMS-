# database/mongodb.py
from pymongo import MongoClient
from scripts.config import MONGO_URI, DATABASE_NAME, COLLECTION_NAME

class MongoDB:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DATABASE_NAME]
        self.collection = self.db[COLLECTION_NAME]

    def insert_many(self, data):
        if data:
            self.collection.insert_many(data)
            print(f"{len(data)} documents inserted into MongoDB.")
        else:
            print("No documents to insert.")