# MongoDB Migration Guide

This document outlines all the changes made to migrate the Food Label Compliance System from PostgreSQL to MongoDB.

## Summary of Changes

### 1. **Database Layer**
- **Removed**: SQLAlchemy ORM, psycopg2 (PostgreSQL driver), alembic (migrations)
- **Added**: Motor (async MongoDB driver), Beanie (ODM for MongoDB with Pydantic)

### 2. **Configuration Updates**

#### `app/core/config.py`
- Changed `DATABASE_URL` to `MONGODB_URL` and `MONGODB_DB_NAME`
- New format: `mongodb://user:password@host:port/database`

```python
MONGODB_URL: str = "mongodb://mongo:mongo_password@localhost:27017/food_label_db?authSource=admin"
MONGODB_DB_NAME: str = "food_label_db"
```

### 3. **Models Migration**

#### Key Changes:
- **From**: `sqlalchemy.Column` based models
- **To**: `beanie.Document` with Pydantic fields
- **ID Handling**: MongoDB uses `ObjectId` (accessible as `_id` in documents)

#### Updated Models:

**User Model** (`app/models/user.py`)
```python
from beanie import Document
from pydantic import EmailStr, Field

class User(Document):
    email: EmailStr = Field(unique=True)
    username: str = Field(unique=True)
    full_name: Optional[str] = None
    hashed_password: str
    role: str = "user"
    is_active: bool = True
    company: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "users"
```

**FoodLabel Model** (`app/models/label.py`)
```python
class FoodLabel(Document):
    user_id: str  # ObjectId as string
    filename: str
    original_filename: Optional[str] = None
    file_path: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "food_labels"
```

**OCRResult, ComplianceResult, ChecklistRule** - Similar pattern with `Document` base class

### 4. **Database Connection**

#### `app/core/database.py`
- Replaced SQLAlchemy engine with Motor AsyncClient
- Uses Beanie for ORM initialization

```python
from motor.motor_asyncio import AsyncClient, AsyncDatabase
from beanie import init_beanie

async def connect_to_mongo():
    """Initialize MongoDB connection"""
    client = AsyncClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    await init_beanie(
        database=db,
        models=[User, FoodLabel, OCRResult, ComplianceResult, ChecklistRule]
    )

async def close_mongo_connection():
    """Close MongoDB connection"""
    if db:
        db.client.close()
```

### 5. **Authentication Updates**

#### `app/core/security.py`
- Changed from synchronous `db.query()` to async `await User.find_one()`
- Uses Beanie's query syntax instead of SQLAlchemy

```python
# Old (SQLAlchemy)
user = db.query(User).filter(User.email == data.email).first()

# New (Beanie/MongoDB)
user = await User.find_one(User.email == data.email)
```

### 6. **API Routes Updates**

#### Pattern for Query Changes:

**SQLAlchemy to Beanie Migration:**

| Operation | SQLAlchemy | Beanie (MongoDB) |
|-----------|-----------|-----------------|
| **Find one** | `db.query(User).filter(User.email == email).first()` | `await User.find_one(User.email == email)` |
| **Find all** | `db.query(User).all()` | `await User.find_all()` |
| **Count** | `db.query(User).count()` | `await User.count()` |
| **Create** | `db.add(user); db.commit()` | `await user.insert()` |
| **Update** | `db.commit()` | `await user.save()` |
| **Delete** | `db.delete(user); db.commit()` | `await user.delete()` |
| **Filter** | `.filter(Model.field == value)` | `.find(Model.field == value)` |

#### Example Route Update (`app/api/routes/auth.py`):

```python
# Old (SQLAlchemy)
@router.post("/register", response_model=Token)
async def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(email=data.email, ...)
    db.add(user)
    db.commit()
    db.refresh(user)

# New (Beanie/MongoDB)
@router.post("/register", response_model=Token)
async def register(data: UserCreate):
    existing = await User.find_one(User.email == data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(email=data.email, ...)
    await user.insert()
```

### 7. **Docker Compose Updates**

#### Changed from PostgreSQL to MongoDB:

```yaml
# Old
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: labelscan
      POSTGRES_PASSWORD: labelscan_secure_pw
      POSTGRES_DB: food_label_db

# New
services:
  mongo:
    image: mongo:7.0-alpine
    environment:
      MONGO_INITDB_ROOT_USERNAME: mongo
      MONGO_INITDB_ROOT_PASSWORD: mongo_password
      MONGO_INITDB_DATABASE: food_label_db
```

### 8. **Requirements Updates**

#### Removed:
- `sqlalchemy==2.0.28`
- `alembic==1.13.1`
- `psycopg2-binary==2.9.9`

#### Added:
- `motor==3.5.0` - Async MongoDB driver
- `beanie==1.26.0` - ODM with Pydantic
- `pymongo==4.6.1` - MongoDB Python driver
- `email-validator==2.1.1` - For Pydantic email validation

### 9. **Application Startup (main.py)**

```python
from app.core.database import connect_to_mongo, close_mongo_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()
```

### 10. **Schema Updates**

#### Handling ObjectId in Responses:

Beanie automatically stores `ObjectId` as `_id`. Update response schemas to handle this:

```python
from pydantic import Field

class UserResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")  # Maps MongoDB's _id to id field
    email: str
    username: str
    
    class Config:
        from_attributes = True
        populate_by_name = True  # Accept both 'id' and '_id'
```

## Migration Checklist

### Phase 1: Core Infrastructure ✅
- [x] Update requirements.txt
- [x] Update config.py (MongoDB connection)
- [x] Update database.py (Motor + Beanie initialization)
- [x] Update models (User, FoodLabel, OCRResult, ComplianceResult, ChecklistRule)
- [x] Update security.py (async queries)
- [x] Update main.py (lifespan management)
- [x] Update docker-compose.yml (MongoDB service)

### Phase 2: API Routes (Needs Manual Update per Route)
- [ ] Update auth routes (app/api/routes/auth.py) - **DONE**
- [ ] Update labels routes (app/api/routes/labels.py) - **IN PROGRESS**
- [ ] Update compliance routes (app/api/routes/compliance.py)
- [ ] Update reports routes (app/api/routes/reports.py)
- [ ] Update admin routes (app/api/routes/admin.py)
- [ ] Update dashboard routes (app/api/routes/dashboard.py)

### Phase 3: Services
- [ ] Update OCR service (if using database queries)
- [ ] Update Validation service (if using database queries)
- [ ] Update Report service (if using database queries)
- [ ] Update AI service (if using database queries)

### Phase 4: Testing
- [ ] Test user registration/login
- [ ] Test file uploads
- [ ] Test compliance checking
- [ ] Test report generation
- [ ] Test admin operations
- [ ] Test dashboard queries

## Important Differences to Remember

### 1. **IDs**
```python
# PostgreSQL: Integer IDs
user.id  # returns: 1, 2, 3...

# MongoDB: ObjectId (converted to string in responses)
user.id  # returns: ObjectId('...')
str(user.id)  # returns: '507f1f77bcf86cd799439011'
```

### 2. **Async/Await**
All database operations must be `await`:
```python
# ❌ Wrong
user = User.find_one(User.email == "test@example.com")

# ✅ Correct
user = await User.find_one(User.email == "test@example.com")
```

### 3. **Relationships**
MongoDB doesn't use foreign keys like SQL:
```python
# Instead of SQL foreign keys, store IDs as strings
label = FoodLabel(
    user_id=str(current_user.id),  # Store ObjectId as string
    ...
)

# Later, fetch the user:
user = await User.get(ObjectId(label.user_id))
```

### 4. **Transactions**
Beanie supports transactions, but they're optional:
```python
# Simple operations don't need transactions
await user.insert()

# For multi-document operations:
async with await Client(...).start_session() as session:
    async with session.start_transaction():
        await user1.insert(session=session)
        await user2.insert(session=session)
```

## Quick MongoDB Queries Reference

```python
# Find by ID
user = await User.get(ObjectId("507f1f77bcf86cd799439011"))

# Find one
user = await User.find_one(User.email == "test@example.com")

# Find many
users = await User.find(User.role == "admin").to_list()

# Count
count = await User.count()

# Update
user.email = "newemail@example.com"
await user.save()

# Delete
await user.delete()

# Complex queries
users = await User.find(
    {
        "$and": [
            {"role": "user"},
            {"is_active": True}
        ]
    }
).to_list()

# Sorting & Limiting
users = await User.find_all().sort("-created_at").skip(10).limit(10).to_list()
```

## Troubleshooting

### Issue: "Module not found" for motor/beanie
**Solution**: Install updated requirements
```bash
pip install -r backend/requirements.txt
```

### Issue: MongoDB connection refused
**Solution**: Ensure MongoDB is running
```bash
# With Docker
docker-compose up mongo

# Or with Docker Desktop
# Start MongoDB container manually
```

### Issue: ObjectId serialization errors
**Solution**: Convert ObjectId to string in responses
```python
return {"_id": str(user.id), "email": user.email}
```

### Issue: Async errors with database operations
**Solution**: Ensure all database calls use `await`
```python
# Always add await
result = await User.find_one(User.email == email)
```

## Next Steps

1. **Update all remaining route files** (labels, compliance, reports, admin, dashboard) following the patterns shown
2. **Update service files** to use Beanie queries instead of SQLAlchemy
3. **Test all endpoints** thoroughly
4. **Remove Alembic migration files** (database/migrations/) - no longer needed
5. **Update database seed scripts** to use Beanie

## Resources

- [Beanie Documentation](https://beanie-odm.readthedocs.io/)
- [Motor Documentation](https://motor.readthedocs.io/)
- [MongoDB Python Driver](https://pymongo.readthedocs.io/)
- [FastAPI with MongoDB](https://fastapi.tiangolo.com/advanced/nosql-databases/)
