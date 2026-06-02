from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.core.config import settings
from app.models.user import User
from app.models.label import FoodLabel, OCRResult, ComplianceResult, ChecklistRule

# Global database instance
db: AsyncIOMotorClient = None


async def connect_to_mongo():
    """Initialize MongoDB connection using Motor and Beanie"""
    global db
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    # Initialize Beanie with models
    await init_beanie(
        database=db,
        document_models=[User, FoodLabel, OCRResult, ComplianceResult, ChecklistRule]
    )
    print(f"Connected to MongoDB: {settings.MONGODB_DB_NAME}")


async def close_mongo_connection():
    """Close MongoDB connection"""
    global db
    if db:
        db.client.close()
        print("MongoDB connection closed")


# Dependency for getting current user's database context
# This is used in FastAPI for dependency injection
async def get_db():
    """Get database instance (for backwards compatibility)"""
    return db
