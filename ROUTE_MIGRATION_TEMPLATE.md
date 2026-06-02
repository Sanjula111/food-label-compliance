# MongoDB Route Migration Template

## Example: Updating labels.py to Use MongoDB

Here's how to migrate each route file from SQLAlchemy to Beanie/MongoDB.

### Before (SQLAlchemy):

```python
from sqlalchemy.orm import Session
from app.core.database import get_db

@router.post("/upload", response_model=FullLabelReport)
async def upload_label(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    label = FoodLabel(
        user_id=current_user.id,
        filename=unique_name,
        ...
    )
    db.add(label)
    db.commit()
    db.refresh(label)
    
    ocr_result = OCRResult(
        label_id=label.id,
        ...
    )
    db.add(ocr_result)
    db.commit()
    
    # Query rules
    active_rules = db.query(ChecklistRule).filter(
        ChecklistRule.is_active == True
    ).all()
```

### After (Beanie/MongoDB):

```python
from bson import ObjectId

@router.post("/upload", response_model=FullLabelReport)
async def upload_label(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    label = FoodLabel(
        user_id=str(current_user.id),  # Convert ObjectId to string
        filename=unique_name,
        ...
    )
    await label.insert()
    
    ocr_result = OCRResult(
        label_id=str(label.id),
        ...
    )
    await ocr_result.insert()
    
    # Query rules
    active_rules = await ChecklistRule.find(
        ChecklistRule.is_active == True
    ).to_list()
```

## Common Patterns

### 1. Create/Insert

```python
# SQLAlchemy
db.add(user)
db.commit()
db.refresh(user)

# Beanie/MongoDB
await user.insert()
# user.id is now available without refresh
```

### 2. Find One

```python
# SQLAlchemy
user = db.query(User).filter(User.email == email).first()

# Beanie/MongoDB
user = await User.find_one(User.email == email)
```

### 3. Find All with Filter

```python
# SQLAlchemy
users = db.query(User).filter(User.role == "admin").all()

# Beanie/MongoDB
users = await User.find(User.role == "admin").to_list()
```

### 4. Count

```python
# SQLAlchemy
count = db.query(User).count()

# Beanie/MongoDB
count = await User.count()
```

### 5. Update

```python
# SQLAlchemy
user.email = "newemail@example.com"
db.commit()

# Beanie/MongoDB
user.email = "newemail@example.com"
await user.save()
```

### 6. Delete

```python
# SQLAlchemy
db.delete(user)
db.commit()

# Beanie/MongoDB
await user.delete()
```

### 7. Complex Filters

```python
# SQLAlchemy - multiple conditions
users = db.query(User).filter(
    User.role == "admin",
    User.is_active == True
).all()

# Beanie/MongoDB
users = await User.find(
    User.role == "admin",
    User.is_active == True
).to_list()

# Or using Beanie syntax
users = await User.find(
    {
        "role": "admin",
        "is_active": True
    }
).to_list()
```

### 8. Pagination

```python
# SQLAlchemy
users = db.query(User).offset(10).limit(20).all()

# Beanie/MongoDB
users = await User.find_all().skip(10).limit(20).to_list()
```

### 9. Sorting

```python
# SQLAlchemy
from sqlalchemy import desc
users = db.query(User).order_by(desc(User.created_at)).all()

# Beanie/MongoDB
users = await User.find_all().sort("-created_at").to_list()
# Ascending: .sort("created_at")
# Descending: .sort("-created_at")
```

### 10. Relationship Handling

**Important**: MongoDB doesn't have JOIN operations like SQL. Instead, store IDs and query separately.

```python
# SQLAlchemy (with foreign key)
class FoodLabel(Base):
    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="labels")

# Later: auto-loads related user
label = db.query(FoodLabel).first()
owner_name = label.owner.full_name  # Works automatically

# MongoDB (store ID, fetch separately)
class FoodLabel(Document):
    user_id: str  # Just the ID as string

# Later: manual fetch
label = await FoodLabel.find_one(...)
user = await User.get(ObjectId(label.user_id))
owner_name = user.full_name
```

## Step-by-Step Route Migration Guide

### Step 1: Remove Dependency Injection
Remove `db: Session = Depends(get_db)` from function parameters

```python
# Before
async def upload_label(..., db: Session = Depends(get_db)):

# After
async def upload_label(...):
```

### Step 2: Update All Database Queries

Replace `db.query()` patterns:

```python
# Before
users = db.query(User).filter(User.email == email).all()

# After
users = await User.find(User.email == email).to_list()
```

### Step 3: Add await to All Database Operations

```python
# Before
user = User(...)
db.add(user)
db.commit()

# After
user = User(...)
await user.insert()
```

### Step 4: Handle ObjectId Conversions

When storing relationships:

```python
# Before (integer ID)
label = FoodLabel(user_id=current_user.id)

# After (ObjectId as string)
label = FoodLabel(user_id=str(current_user.id))
```

### Step 5: Update Return Statements

If returning Pydantic models, ensure ObjectId is handled:

```python
# If using response_model
user_dict = user.dict()
user_dict['_id'] = str(user.id)
return UserResponse(**user_dict)

# Or set alias in schema
class UserResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")
```

## Migration Order (Recommended)

1. **auth.py** ✅ (Already done)
2. **labels.py** - Most complex, many database operations
3. **compliance.py** - Depends on labels
4. **reports.py** - Query-heavy, can be last
5. **admin.py** - User management operations
6. **dashboard.py** - Read-heavy, aggregation operations

## Services Migration

Similar approach for service files (`app/services/`):

```python
# Before
def validate(ocr_data, rules: List[ChecklistRule]):
    for rule in rules:
        check_rule(rule)

# After (if service queries database)
async def validate(ocr_data, rules_query):
    rules = await ChecklistRule.find_all().to_list()
    for rule in rules:
        check_rule(rule)
```

## Testing After Migration

```python
# Test file: tests/test_mongodb_migration.py

import pytest
from app.models.user import User
from app.core.database import connect_to_mongo, close_mongo_connection

@pytest.fixture
async def setup_db():
    await connect_to_mongo()
    yield
    await close_mongo_connection()

@pytest.mark.asyncio
async def test_user_creation(setup_db):
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password="hashed",
    )
    await user.insert()
    
    found_user = await User.find_one(User.email == "test@example.com")
    assert found_user is not None
    assert found_user.username == "testuser"
```

## Common Issues & Solutions

### Issue 1: Blocking Operations
```python
# ❌ Wrong - blocking
user = User.find_one(...)

# ✅ Correct - async
user = await User.find_one(...)
```

### Issue 2: Missing await
```python
# ❌ Wrong - returns coroutine
users = User.find_all().to_list()

# ✅ Correct
users = await User.find_all().to_list()
```

### Issue 3: ObjectId in JSON responses
```python
# ❌ Wrong - ObjectId not JSON serializable
return {"id": user.id}

# ✅ Correct - convert to string
return {"_id": str(user.id)}
```

### Issue 4: Missing imports
```python
# Add to any file using ObjectId
from bson import ObjectId
```

## Performance Tips

1. **Index frequently queried fields** - Beanie auto-creates indexes for unique fields
2. **Use `.to_list()` to fetch results** - Don't iterate coroutines
3. **Pagination for large result sets** - Use `.skip()` and `.limit()`
4. **Batch inserts for multiple documents**:
```python
users = [User(...), User(...)]
await User.insert_many(users)
```

5. **Use projection to fetch specific fields**:
```python
await User.find_all().project({"email": 1, "username": 1}).to_list()
```
