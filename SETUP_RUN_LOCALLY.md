# 🚀 Complete Setup Guide - Run Locally on Your Laptop

## Prerequisites Check

Before starting, make sure you have these installed:

### Required Software
1. **Python 3.8+** - [Download](https://www.python.org/downloads/)
2. **Node.js & npm** - [Download](https://nodejs.org/)
3. **MongoDB** - One of:
   - Docker Desktop - [Download](https://www.docker.com/products/docker-desktop)
   - OR Local MongoDB - [Download](https://www.mongodb.com/try/download/community)
4. **Git** (optional) - [Download](https://git-scm.com/)

### Verify Installation
Open PowerShell and run:
```powershell
python --version      # Should show Python 3.8+
node --version        # Should show v14+
npm --version         # Should show 6.0+
docker --version      # If using Docker
```

---

## Step 1: Navigate to Project Directory

```powershell
cd C:\Users\sanju\Desktop\food-label-compliance-system\food-label-compliance
```

---

## Step 2: Setup Backend

### 2.1 Navigate to Backend Folder
```powershell
cd backend
```

### 2.2 Create Python Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2.3 Install Python Dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.4 Setup Environment File
```powershell
# Copy template to .env
copy .env.template .env

# Edit the .env file with your settings
# Open in notepad or your editor
notepad .env
```

**Important values in .env:**
```ini
# For local MongoDB (choose one):

# Option A: Using Docker (recommended)
MONGODB_URL=mongodb://mongo:mongo_password@localhost:27017/food_label_db?authSource=admin
MONGODB_DB_NAME=food_label_db

# Option B: Local MongoDB (no Docker)
MONGODB_URL=mongodb://localhost:27017/food_label_db
MONGODB_DB_NAME=food_label_db
```

---

## Step 3: Start MongoDB

### Option A: Using Docker (Easiest)

```powershell
# Go back to project root
cd ..

# Start MongoDB with Docker Compose
docker-compose up mongo

# MongoDB will be running on localhost:27017
```

**Leave this terminal open** - MongoDB keeps running in the background.

### Option B: Local MongoDB (No Docker)

1. Download MongoDB Community Edition: https://www.mongodb.com/try/download/community
2. Install it
3. Run MongoDB service:
```powershell
# Windows command line
mongod

# Or if installed as service
net start MongoDB
```

---

## Step 4: Start Backend Server

**Open a NEW PowerShell terminal** (keep MongoDB running in the previous one)

```powershell
# Navigate to backend
cd C:\Users\sanju\Desktop\food-label-compliance-system\food-label-compliance\backend

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start the backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
✅ Food Label Compliance System started
```

**Leave this terminal open** - Backend keeps running.

---

## Step 5: Start Frontend

**Open a THIRD PowerShell terminal**

```powershell
# Navigate to frontend
cd C:\Users\sanju\Desktop\food-label-compliance-system\food-label-compliance\frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

You should see:
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
➜  Press h to show help
```

---

## Step 6: Test the Application

### 6.1 Open the Frontend
Open your browser and go to:
```
http://localhost:5173
```

You should see the login page.

### 6.2 Test Registration
```
Email: test@example.com
Username: testuser
Password: TestPassword123!
Full Name: Test User
Company: Test Company
```

Click "Register"

### 6.3 Test Login
Use the credentials you just created:
```
Email: test@example.com
Password: TestPassword123!
```

### 6.4 Test API Directly (Optional)
Open another terminal and test the API:

```powershell
# Test API health
curl http://localhost:8000/health

# Register via API
curl -X POST http://localhost:8000/api/auth/register `
  -H "Content-Type: application/json" `
  -d '{
    "email": "api@example.com",
    "username": "apiuser",
    "password": "TestPassword123!",
    "full_name": "API User",
    "company": "Test"
  }'
```

---

## 📋 Quick Reference - Three Terminals Needed

### Terminal 1: MongoDB
```powershell
docker-compose up mongo
# Or: mongod
```
**Status:** Keeps running in background

### Terminal 2: Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
**Status:** Server at http://localhost:8000

### Terminal 3: Frontend
```powershell
cd frontend
npm run dev
```
**Status:** Server at http://localhost:5173

---

## 🐛 Common Issues & Fixes

### Issue 1: Python Virtual Environment Not Activating
```powershell
# Try this instead:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1

# Or use direct path:
python -m pip install -r requirements.txt
```

### Issue 2: MongoDB Connection Refused
```powershell
# Check if MongoDB is running
# If using Docker:
docker ps | findstr mongo

# If not running:
docker-compose up mongo

# If using local MongoDB:
mongod
```

### Issue 3: Port Already in Use

If ports are taken:
```powershell
# Find process using port
netstat -ano | findstr :8000
# Kill it:
taskkill /PID <PID> /F

# Or change port in uvicorn:
uvicorn main:app --reload --port 8001

# Or change frontend port in vite.config.js
# Search for "port: 5173" and change it
```

### Issue 4: Node Modules Missing
```powershell
cd frontend
rm -r node_modules package-lock.json
npm install
npm run dev
```

### Issue 5: Dependencies Error
```powershell
cd backend
pip cache purge
pip install --force-reinstall -r requirements.txt
```

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│          Your Laptop                                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Frontend (React)          Backend (FastAPI)        │
│  http://localhost:5173  <-> http://localhost:8000  │
│       (Port 5173)                (Port 8000)        │
│         │                              │            │
│         └──────────┬───────────────────┘            │
│                    │                                │
│              MongoDB                                │
│           (Port 27017)                              │
│     (Docker or Local)                               │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## ✅ Verification Checklist

After starting all three components:

- [ ] MongoDB running on port 27017
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Can see login page at http://localhost:5173
- [ ] Can register a new user
- [ ] Can login with registered user
- [ ] API health check passes: http://localhost:8000/health
- [ ] API docs available at: http://localhost:8000/docs

---

## 🎯 Next Steps

Once everything is running:

1. **Test File Upload**: Try uploading a food label image
2. **Test Compliance Check**: Run compliance validation
3. **View Reports**: Generate and view compliance reports
4. **Admin Panel**: Access admin features if logged in as admin

---

## 🧹 Cleanup & Restart

### Stop Everything
Press **CTRL+C** in each terminal:
1. Frontend (Terminal 3)
2. Backend (Terminal 2)
3. MongoDB (Terminal 1)

### Fresh Start
```powershell
# Clear MongoDB data (if using Docker)
docker-compose down -v

# Or just stop containers
docker-compose down

# Restart
docker-compose up mongo
```

### Clean Installation
```powershell
# Remove everything and start fresh
docker-compose down -v
rmdir /s backend\venv
rmdir /s frontend\node_modules
# Then follow Steps 2-5 again
```

---

## 💡 Tips for Development

### Enable Hot Reload
Both frontend and backend have hot reload enabled:
- **Backend**: Change Python files → auto-restarts
- **Frontend**: Change React files → auto-refreshes browser

### View API Documentation
While backend is running, visit:
```
http://localhost:8000/docs
```

This shows all available API endpoints with test interface.

### Check Database Content
Use MongoDB Compass (visual tool):
1. Download: https://www.mongodb.com/products/compass
2. Connect to: `mongodb://localhost:27017`
3. Browse collections and documents

### View Backend Logs
All API requests are logged in the terminal where backend is running.

---

## 📞 Troubleshooting Guide

**If something doesn't work:**

1. ✅ Check if all 3 services are running (MongoDB, Backend, Frontend)
2. ✅ Check .env file has correct MongoDB URL
3. ✅ Check ports 8000, 5173, 27017 are free
4. ✅ Check internet connection
5. ✅ Look at error messages in terminals
6. ✅ Try killing terminals and restarting in order (MongoDB → Backend → Frontend)

---

## ⏱️ Timing

| Step | Time | Notes |
|------|------|-------|
| Prerequisites check | 5 min | One time |
| Backend setup | 10 min | First time: includes downloads |
| Frontend setup | 5 min | First time: includes npm install |
| Start MongoDB | 1 min | Every time |
| Start Backend | 1 min | Every time |
| Start Frontend | 1 min | Every time |
| **Total First Time** | **22 min** | |
| **Subsequent Times** | **3 min** | Just start 3 services |

---

## 🎉 You're All Set!

Your complete Food Label Compliance System is now running locally:
- ✅ Database (MongoDB)
- ✅ Backend API (FastAPI)
- ✅ Frontend (React)

Enjoy! 🚀
