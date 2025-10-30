import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from datetime import datetime
from logger import setup_logger

logger = setup_logger(__name__)
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DBNAME", "crypto_bot")

_client = AsyncIOMotorClient(MONGO_URI)
db = _client[DB_NAME]

async def init_db():
    logger.info("Initializing MongoDB and ensuring indexes...")
    await db.queries.create_index("user_id")
    await db.queries.create_index("address")
    logger.info("MongoDB indexes ready.")

async def save_query(user_id: int, address: str, report: str):
    logger.info(f"Saving query for user={user_id} address={address}")
    doc = {
        "user_id": user_id,
        "address": address.lower(),
        "report": report,
        "created_at": datetime.utcnow(),
    }
    await db.queries.insert_one(doc)
    logger.info("Query saved successfully.")

async def get_recent_queries(user_id: int, limit: int = 20):
    logger.info(f"Fetching recent queries for user={user_id}")
    cursor = db.queries.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    result = await cursor.to_list(length=limit)
    logger.info(f"Fetched {len(result)} records.")
    return result
