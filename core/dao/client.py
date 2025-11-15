import pymongo
import os
from core.utils.constants import MONGO_URI

# Create a single, global MongoClient instance
mongo_client = pymongo.MongoClient(MONGO_URI)

hireglide_db = mongo_client.get_database(HIREGLIDE_DB_NAME)