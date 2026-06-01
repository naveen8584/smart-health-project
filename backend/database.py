from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "smart_hospital")

# Async client for FastAPI
client = AsyncIOMotorClient(MONGODB_URL)
database = client[DATABASE_NAME]

# Collections
users_collection = database.get_collection("users")
doctors_collection = database.get_collection("doctors")
patients_collection = database.get_collection("patients")
appointments_collection = database.get_collection("appointments")
reports_collection = database.get_collection("reports")
prescriptions_collection = database.get_collection("prescriptions")

# Sync client for scripts
sync_client = MongoClient(MONGODB_URL)
sync_database = sync_client[DATABASE_NAME]

async def create_indexes():
    """Create indexes for better query performance"""
    await users_collection.create_index("username", unique=True)
    await users_collection.create_index("email", unique=True)
    await doctors_collection.create_index("user_id")
    await patients_collection.create_index("user_id")
    await appointments_collection.create_index("patient_id")
    await appointments_collection.create_index("doctor_id")
    await reports_collection.create_index("patient_id")
    await prescriptions_collection.create_index("patient_id")
    await prescriptions_collection.create_index("doctor_id")
