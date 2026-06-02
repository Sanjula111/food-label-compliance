# MongoDB Migration - Quick Start Guide

## Overview
The Food Label Compliance System has been migrated from PostgreSQL to MongoDB. This guide helps you get started with the new setup.

## ✅ What's Already Done

### Infrastructure Changes
- ✅ Replaced SQLAlchemy (PostgreSQL ORM) with Beanie (MongoDB ODM)
- ✅ Updated all models to use Beanie Document classes
- ✅ Converted database.py to use Motor (async MongoDB driver)
- ✅ Updated docker-compose.yml to use MongoDB instead of PostgreSQL
- ✅ Updated requirements.txt with new dependencies
- ✅ Updated config.py for MongoDB connection string
- ✅ Updated security.py for async MongoDB queries
- ✅ Updated main.py for MongoDB initialization
- ✅ Updated auth routes to use MongoDB
- ✅ Created comprehensive migration guides

### Configuration Files Updated
- ✅ [requirements.txt](requirements.txt) - New dependencies: motor, beanie, pymongo
- ✅ [app/core/config.py](app/core/config.py) - MongoDB connection settings
- ✅ [app/core/database.py](app/core/database.py) - Beanie initialization
- ✅ [app/core/security.py](app/core/security.py) - Async auth with MongoDB
- ✅ [docker-compose.yml](../docker-compose.yml) - MongoDB service instead of PostgreSQL
- ✅ [.env.template](.env.template) - MongoDB connection examples
- ✅ [main.py](main.py) - Lifespan management with MongoDB

### Models Updated
- ✅ [app/models/user.py](app/models/user.py)
- ✅ [app/models/label.py](app/models/label.py)

### Routes Updated
- ✅ [app/api/routes/auth.py](app/api/routes/auth.py)

## ⏳ What Still Needs to Be Done

### API Routes (Pattern provided in ROUTE_MIGRATION_TEMPLATE.md)
- [ ] [labels.py](app/api/routes/labels.py) - Upload, retrieve labels
- [ ] [compliance.py](app/api/routes/compliance.py) - Compliance checks
- [ ] [reports.py](app/api/routes/reports.py) - Report generation
- [ ] [admin.py](app/api/routes/admin.py) - Admin operations
- [ ] [dashboard.py](app/api/routes/dashboard.py) - Dashboard queries

### Service Files (if they use database queries)
- [ ] [ocr_service.py](app/services/ocr/ocr_service.py)
- [ ] [validation_service.py](app/services/validation/validation_service.py)
- [ ] [report_service.py](app/services/report/report_service.py)
- [ ] [ai_service.py](app/services/ai/ai_service.py)

### Database Migrations
- [ ] Remove Alembic migration files (no longer needed)
- [ ] Create optional seed script for initial data

## 🚀 Getting Started

### Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.template .env

# Edit .env with your MongoDB details
# Default for Docker: MONGODB_URL=mongodb://mongo:mongo_password@localhost:27017/food_label_db?authSource=admin
```

### Step 3: Run with Docker

```bash
# From project root
docker-compose up

# This starts:
# - MongoDB (port 27017)
# - Redis (port 6379)
# - FastAPI Backend (port 8000)
# - React Frontend (port 3000)
```

### Step 4: Run Local Development

If you have MongoDB running locally:

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Set up environment
cd backend
cp .env.template .env
# Edit .env to use local MongoDB: mongodb://localhost:27017/food_label_db

# Start the backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Step 5: Test the API

```bash
# Register a new user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "testpass123",
    "full_name": "Test User"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }'

# Check health
curl http://localhost:8000/health
```

## 📝 Migration Patterns

### Quick Reference for Updating Routes

All remaining routes follow the same pattern. Here's the conversion template:

#### Before (SQLAlchemy/PostgreSQL):
```python
@router.get("/items")
async def get_items(db: Session = Depends(get_db)):
    items = db.query(Item).filter(Item.status == "active").all()
    return items
```

#### After (Beanie/MongoDB):
```python
@router.get("/items")
async def get_items():
    items = await Item.find(Item.status == "active").to_list()
    return items
```

### Key Changes:
1. Remove `db: Session = Depends(get_db)` parameter
2. Change `db.query()` to `await Model.find()` or `await Model.find_one()`
3. Add `.to_list()` for multiple results
4. Add `await` for all async operations
5. Convert ID references from integers to ObjectId strings

See [ROUTE_MIGRATION_TEMPLATE.md](../ROUTE_MIGRATION_TEMPLATE.md) for complete examples.

## 🔗 MongoDB Connection Options

### Option 1: Docker (Recommended)
```
MONGODB_URL=mongodb://mongo:mongo_password@localhost:27017/food_label_db?authSource=admin
```

### Option 2: Local MongoDB
```
MONGODB_URL=mongodb://localhost:27017/food_label_db
```

### Option 3: MongoDB Atlas (Cloud)
```
MONGODB_URL=mongodb+srv://username:password@cluster-name.mongodb.net/food_label_db?retryWrites=true&w=majority
```

## 📚 Documentation Files

- **[MONGODB_MIGRATION_GUIDE.md](../MONGODB_MIGRATION_GUIDE.md)** - Comprehensive migration details
- **[ROUTE_MIGRATION_TEMPLATE.md](../ROUTE_MIGRATION_TEMPLATE.md)** - Pattern templates for updating routes
- **[MongoDB Beanie Docs](https://beanie-odm.readthedocs.io/)** - Official Beanie documentation
- **[Motor Docs](https://motor.readthedocs.io/)** - Async MongoDB driver docs

## 🐛 Troubleshooting

### MongoDB Connection Issues

```bash
# Check if MongoDB is running
docker ps | grep mongo

# View MongoDB logs
docker-compose logs mongo

# Restart MongoDB
docker-compose restart mongo
```

### Python Dependencies Issues

```bash
# Reinstall requirements
pip install --force-reinstall -r backend/requirements.txt

# Clear pip cache
pip cache purge
pip install -r backend/requirements.txt
```

### Test Database Connection

```python
# Create a test script: test_db.py
from motor.motor_asyncio import AsyncClient
import asyncio

async def test():
    client = AsyncClient("mongodb://mongo:mongo_password@localhost:27017/food_label_db?authSource=admin")
    db = client.food_label_db
    result = await db.command("ping")
    print(result)
    client.close()

asyncio.run(test())
```

### Port Conflicts

If ports 27017, 6379, or 8000 are already in use:

```bash
# Find process using port
lsof -i :27017  # or :6379, :8000

# Kill the process
kill -9 <PID>

# Or change Docker ports in docker-compose.yml
```

## ✨ Features After Migration

- ✅ Async/await throughout the codebase
- ✅ Built-in data validation with Pydantic
- ✅ Flexible schema with MongoDB (add fields without migrations)
- ✅ Better performance with async operations
- ✅ Scalable document storage
- ✅ No need for Alembic migrations

## 📊 Performance Tips

1. **Indexes**: Beanie automatically indexes unique fields. Add indexes for frequently queried fields:
   ```python
   class User(Document):
       email: EmailStr = Field(unique=True)  # Auto-indexed
       
       class Settings:
           indexes = ["created_at", "role"]  # Add custom indexes
   ```

2. **Pagination**: Always use `.skip()` and `.limit()` for large result sets
   ```python
   users = await User.find_all().skip(0).limit(20).to_list()
   ```

3. **Batch Operations**: Insert multiple documents efficiently
   ```python
   await ChecklistRule.insert_many(rules_list)
   ```

## 🔐 Security Notes

- Update `SECRET_KEY` in `.env` for production
- Use strong MongoDB credentials in production
- Enable MongoDB authentication in docker-compose.yml
- Consider IP whitelist for MongoDB Atlas

## 📞 Support

For issues or questions:
1. Check [MONGODB_MIGRATION_GUIDE.md](../MONGODB_MIGRATION_GUIDE.md)
2. Review [ROUTE_MIGRATION_TEMPLATE.md](../ROUTE_MIGRATION_TEMPLATE.md)
3. Check [Beanie documentation](https://beanie-odm.readthedocs.io/)

## 🎯 Next Steps

1. **Complete route migrations** using the provided templates
2. **Test all endpoints** thoroughly
3. **Update service files** if they contain database queries
4. **Run integration tests** with MongoDB
5. **Deploy** with confidence!
