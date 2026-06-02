# MongoDB Beanie - Cheat Sheet

Quick reference for converting SQLAlchemy/PostgreSQL code to MongoDB/Beanie.

## Import Changes

### Before (SQLAlchemy)
```python
from sqlalchemy.orm import Session
from app.core.database import get_db
```

### After (Beanie)
```python
# No Session import needed
# No get_db dependency needed
from bson import ObjectId  # Only if working with IDs
```

---

## Function Signature Changes

### Before
```python
@router.get("/items")
async def get_items(db: Session = Depends(get_db)):
    ...
```

### After
```python
@router.get("/items")
async def get_items():
    ...
```

---

## Query Reference

| Operation | SQLAlchemy | Beanie | Notes |
|-----------|-----------|--------|-------|
| **Find by ID** | `db.query(User).filter(User.id == 1).first()` | `await User.get(ObjectId("..."))` | Use ObjectId |
| **Find one** | `db.query(User).filter(User.email == "...").first()` | `await User.find_one(User.email == "...")` | Must await |
| **Find all** | `db.query(User).all()` | `await User.find_all().to_list()` | Need `.to_list()` |
| **Find with filter** | `db.query(User).filter(User.role == "admin").all()` | `await User.find(User.role == "admin").to_list()` |  |
| **Count** | `db.query(User).count()` | `await User.count()` | Returns int |
| **Create** | `db.add(user); db.commit()` | `await user.insert()` | One call |
| **Update** | `user.field = val; db.commit()` | `user.field = val; await user.save()` | Simpler |
| **Delete** | `db.delete(user); db.commit()` | `await user.delete()` | One call |
| **Limit** | `.limit(10)` | `.limit(10)` | Same |
| **Skip** | `.offset(10)` | `.skip(10)` | Different name |
| **Sort** | `.order_by(User.created_at.desc())` | `.sort("-created_at")` | Simpler syntax |
| **Filter multiple** | `.filter(A, B, C)` | `.find(A, B, C)` | Same idea |

---

## Common Patterns

### Get All Users
```python
# Old
users = db.query(User).all()

# New
users = await User.find_all().to_list()
```

### Find Active Users
```python
# Old
active = db.query(User).filter(User.is_active == True).all()

# New
active = await User.find(User.is_active == True).to_list()
```

### Create New Record
```python
# Old
user = User(email="test@example.com", ...)
db.add(user)
db.commit()
db.refresh(user)

# New
user = User(email="test@example.com", ...)
await user.insert()
# user.id is ready immediately
```

### Update Record
```python
# Old
user.status = "active"
db.commit()

# New
user.status = "active"
await user.save()
```

### Delete Record
```python
# Old
db.delete(user)
db.commit()

# New
await user.delete()
```

### Get User by Email
```python
# Old
user = db.query(User).filter(User.email == email).first()

# New
user = await User.find_one(User.email == email)
```

### Find and Update
```python
# Old
user = db.query(User).filter(User.id == user_id).first()
if user:
    user.status = "updated"
    db.commit()

# New
user = await User.get(ObjectId(user_id))
if user:
    user.status = "updated"
    await user.save()
```

### Pagination
```python
# Old
users = db.query(User).offset(10).limit(20).all()

# New
users = await User.find_all().skip(10).limit(20).to_list()
```

### Sorting
```python
# Old
users = db.query(User).order_by(User.created_at.desc()).all()

# New
users = await User.find_all().sort("-created_at").to_list()

# Ascending (newest first)
.sort("-created_at")
# Descending (oldest first)
.sort("created_at")
```

### Complex Filters
```python
# Old
from sqlalchemy import and_
users = db.query(User).filter(
    and_(User.role == "admin", User.is_active == True)
).all()

# New
users = await User.find(
    User.role == "admin",
    User.is_active == True
).to_list()

# Or using dict syntax
users = await User.find(
    {"role": "admin", "is_active": True}
).to_list()
```

### Count Records
```python
# Old
count = db.query(User).count()

# New
count = await User.count()
```

---

## Exception Handling

### Before
```python
from sqlalchemy.exc import IntegrityError

try:
    db.add(user)
    db.commit()
except IntegrityError:
    raise HTTPException(status_code=400, detail="Duplicate")
```

### After
```python
from pymongo import errors

try:
    await user.insert()
except errors.DuplicateKeyError:
    raise HTTPException(status_code=400, detail="Duplicate")
```

---

## Response Handling

### Return Single Document
```python
# Before
return user

# After (if using Pydantic schema)
user_dict = user.dict()
user_dict['_id'] = str(user.id)
return UserResponse(**user_dict)

# Or simpler
return user  # Beanie documents are Pydantic compatible
```

### Return List of Documents
```python
# Before
return users

# After (usually fine as-is)
users = await User.find_all().to_list()
return users
```

---

## ID Handling

### Getting an ID
```python
# SQLAlchemy - integer ID
user.id  # Returns: 1, 2, 3...

# Beanie - ObjectId (auto-generated)
user.id  # Returns: ObjectId('507f1f77bcf86cd799439011')
str(user.id)  # Returns: '507f1f77bcf86cd799439011'
```

### Storing ID Reference
```python
# When creating a related document
label = FoodLabel(
    user_id=str(current_user.id)  # Convert ObjectId to string
)

# When fetching related document
user = await User.get(ObjectId(label.user_id))  # Convert string to ObjectId
```

### Using ID in Queries
```python
# Get user by ID
user = await User.get(ObjectId("507f1f77bcf86cd799439011"))

# If you have the ID as string
user_id_str = "507f1f77bcf86cd799439011"
user = await User.get(ObjectId(user_id_str))
```

---

## Dependency Removal

### Old Pattern (SQLAlchemy)
```python
from fastapi import Depends
from app.core.database import get_db
from sqlalchemy.orm import Session

@router.get("/items")
async def get_items(db: Session = Depends(get_db)):
    items = db.query(Item).all()
    return items
```

### New Pattern (Beanie)
```python
@router.get("/items")
async def get_items():
    items = await Item.find_all().to_list()
    return items
```

---

## Common Mistakes ❌ vs ✅

### Mistake 1: Forgetting await
```python
# ❌ Wrong - returns coroutine object
user = User.find_one(User.email == "test@example.com")

# ✅ Correct
user = await User.find_one(User.email == "test@example.com")
```

### Mistake 2: Not using .to_list()
```python
# ❌ Wrong - returns cursor
users = await User.find_all()
for user in users:  # Error!
    print(user)

# ✅ Correct
users = await User.find_all().to_list()
for user in users:
    print(user)
```

### Mistake 3: Using integer ID
```python
# ❌ Wrong - MongoDB uses ObjectId
user = await User.get(1)

# ✅ Correct
user = await User.get(ObjectId("507f1f77bcf86cd799439011"))
```

### Mistake 4: Not converting ObjectId to string for storage
```python
# ❌ Wrong - can't serialize ObjectId directly
label = FoodLabel(user_id=current_user.id)

# ✅ Correct
label = FoodLabel(user_id=str(current_user.id))
```

### Mistake 5: Forgetting to save after update
```python
# ❌ Wrong - changes not persisted
user.email = "new@example.com"
# Forgot to save!

# ✅ Correct
user.email = "new@example.com"
await user.save()
```

---

## Field Types in Beanie

```python
from beanie import Document, Field
from pydantic import EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class MyModel(Document):
    # Basic types
    name: str  # Required string
    email: EmailStr  # Email validation
    age: Optional[int] = None  # Optional
    is_active: bool = True  # With default
    
    # Collections
    tags: List[str] = []  # Array field
    metadata: dict = {}  # Dictionary field
    
    # Date/Time
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Unique constraint
    username: str = Field(unique=True)
    
    # Indexed
    status: str  # Add to class Settings for index
    
    # Enum
    role: str = "user"  # Or use Enum class
    
    class Settings:
        name = "my_models"  # Collection name
        indexes = ["created_at", "status"]  # Custom indexes
```

---

## Async Context Management

### Before (SQLAlchemy)
```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### After (Beanie)
```python
async def connect_to_mongo():
    await init_beanie(...)

async def close_mongo_connection():
    # Close connections
```

Used in:
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()
```

---

## Quick Copy-Paste Templates

### Template 1: Simple GET
```python
@router.get("/items/{item_id}")
async def get_item(item_id: str):
    item = await Item.get(ObjectId(item_id))
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item
```

### Template 2: List with Filter
```python
@router.get("/items")
async def list_items(status: Optional[str] = None):
    if status:
        items = await Item.find(Item.status == status).to_list()
    else:
        items = await Item.find_all().to_list()
    return items
```

### Template 3: Create
```python
@router.post("/items")
async def create_item(data: ItemCreate):
    item = Item(**data.dict())
    await item.insert()
    return item
```

### Template 4: Update
```python
@router.put("/items/{item_id}")
async def update_item(item_id: str, data: ItemUpdate):
    item = await Item.get(ObjectId(item_id))
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    
    update_data = data.dict(exclude_unset=True)
    await item.update({"$set": update_data})
    return item
```

### Template 5: Delete
```python
@router.delete("/items/{item_id}")
async def delete_item(item_id: str):
    item = await Item.get(ObjectId(item_id))
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    await item.delete()
    return {"status": "deleted"}
```

---

## Debug Tips

### Check MongoDB Connection
```python
# Add to main.py
try:
    await connect_to_mongo()
    print("✅ MongoDB connected")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
```

### Print Query Results
```python
users = await User.find_all().to_list()
print(f"Found {len(users)} users")
for user in users:
    print(user.dict())
```

### Check ObjectId Conversion
```python
from bson import ObjectId

user_id = "507f1f77bcf86cd799439011"
obj_id = ObjectId(user_id)
print(f"String: {user_id}")
print(f"ObjectId: {obj_id}")
print(f"Back to String: {str(obj_id)}")
```

---

That's all you need! Reference this sheet while updating routes. 🚀
