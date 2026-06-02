# 🏷️ LabelScan — Food Label Compliance System

> AI-powered food label compliance checking for Sri Lankan regulations.  
> Built with FastAPI · React · PostgreSQL · EasyOCR · Claude AI

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![React](https://img.shields.io/badge/react-18-61dafb)

---

## 📋 Table of Contents

- [System Overview](#system-overview)
- [Architecture](#architecture)
- [Features](#features)
- [Quick Start](#quick-start)
- [Manual Setup](#manual-setup)
- [Docker Deployment](#docker-deployment)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Sri Lankan Regulations](#sri-lankan-regulations)
- [Configuration](#configuration)

---

## System Overview

LabelScan automates food label compliance validation for the Sri Lankan market. Upload a label image or PDF — the system runs OCR, validates against 15 regulatory rules, scores compliance 0-100%, and generates a downloadable PDF report with AI-powered recommendations.

**Regulation basis:** Food (Labelling & Advertising) Regulations No. 1 of 2005, Sri Lanka Standards Institution (SLSI).

---

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   React Frontend│────▶│  FastAPI Backend  │────▶│  PostgreSQL DB  │
│   (Vite + TW)  │     │  (Python 3.11)   │     │                 │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                              │        │
                    ┌─────────┘        └──────────┐
                    ▼                              ▼
             ┌─────────────┐              ┌──────────────┐
             │  OCR Engine  │              │  Claude AI   │
             │ EasyOCR +   │              │  (Anthropic) │
             │ Tesseract   │              └──────────────┘
             └─────────────┘
```

### Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Frontend   | React 18, Vite, Tailwind CSS, Recharts |
| Backend    | Python 3.11, FastAPI, SQLAlchemy  |
| Database   | PostgreSQL 16                     |
| OCR        | EasyOCR (en/si/ta), Tesseract, OpenCV |
| AI         | Anthropic Claude (claude-sonnet-4) |
| PDF Report | ReportLab                         |
| Auth       | JWT (python-jose)                 |
| Cache      | Redis                             |
| Container  | Docker, Docker Compose            |

---

## Features

### 🔍 OCR Extraction
- Supports JPG, PNG, WEBP, PDF uploads
- Dual-engine: EasyOCR (primary) + Tesseract (fallback)
- OpenCV image preprocessing (denoise, deskew, threshold)
- Extracts 14 structured fields:
  - Product name, Ingredients, Expiry date, Manufacturing date
  - Net weight, Barcode, Manufacturer name & address
  - Nutrition facts, Batch number, Warnings, Storage instructions
  - Sinhala text, Tamil text

### ✅ Compliance Validation
- 15 regulatory rules (configurable by admin)
- PASS / FAIL / WARNING per rule
- Overall compliance score (0–100%)
- Severity levels: error, warning, info
- Sri Lankan trilingual check (Sinhala + Tamil + English)

### 🤖 AI Analysis (Claude)
- Intelligent compliance narrative
- Risk level assessment (Low/Medium/High)
- Specific actionable recommendations
- Regulatory context for Sri Lankan market

### 📄 PDF Report Generation
- Professional branded PDF via ReportLab
- Compliance summary, extracted fields, checklist breakdown
- AI analysis section, recommendations, regulatory references
- Downloadable from results page or history

### 🔐 Authentication
- JWT-based auth (register/login)
- Role-based access (user/admin/superadmin)
- Admin can manage checklist rules
- Demo account for testing

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 14+ running locally
- (Optional) Anthropic API key for AI features

### 1. Clone & Setup

```bash
git clone <repo-url>
cd food-label-compliance
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.template .env
# Edit .env — set DATABASE_URL and optionally ANTHROPIC_API_KEY

# Create database
createdb food_label_db         # or use psql

# Start server (auto-creates tables on first run)
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:3000
```

### 4. Login

- Open http://localhost:3000
- Click **"Try Demo Account"** for instant access
- Or register a new account

---

## Docker Deployment

```bash
# Copy and configure environment
cp backend/.env.template backend/.env
# Set ANTHROPIC_API_KEY in backend/.env

# Build and start all services
docker-compose up --build -d

# View logs
docker-compose logs -f backend

# Stop
docker-compose down
```

Services:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432

---

## API Reference

### Authentication
| Method | Endpoint             | Description        |
|--------|---------------------|--------------------|
| POST   | /api/auth/register  | Create account     |
| POST   | /api/auth/login     | Sign in            |
| POST   | /api/auth/demo-login| Demo account       |
| GET    | /api/auth/me        | Current user       |

### Labels
| Method | Endpoint              | Description               |
|--------|-----------------------|---------------------------|
| POST   | /api/labels/upload    | Upload + analyze label    |
| GET    | /api/labels/          | List user's labels        |
| GET    | /api/labels/{id}      | Get label with results    |
| DELETE | /api/labels/{id}      | Delete label              |

### Reports
| Method | Endpoint                | Description         |
|--------|------------------------|---------------------|
| GET    | /api/reports/download/{id} | Download PDF report |

### Admin (Admin role required)
| Method | Endpoint             | Description         |
|--------|---------------------|---------------------|
| GET    | /api/admin/rules    | List checklist rules|
| POST   | /api/admin/rules    | Create rule         |
| PUT    | /api/admin/rules/{id}| Update rule        |
| DELETE | /api/admin/rules/{id}| Delete rule        |
| GET    | /api/admin/users    | List all users      |

### Dashboard
| Method | Endpoint              | Description     |
|--------|-----------------------|-----------------|
| GET    | /api/dashboard/stats  | Dashboard stats |

---

## Project Structure

```
food-label-compliance/
├── backend/
│   ├── main.py                          # FastAPI app entry
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.template
│   └── app/
│       ├── api/routes/                  # API endpoints
│       │   ├── auth.py
│       │   ├── labels.py
│       │   ├── compliance.py
│       │   ├── reports.py
│       │   ├── admin.py
│       │   └── dashboard.py
│       ├── core/
│       │   ├── config.py                # Settings
│       │   ├── database.py              # SQLAlchemy
│       │   └── security.py             # JWT utils
│       ├── models/
│       │   ├── user.py
│       │   └── label.py                 # FoodLabel, OCRResult, ComplianceResult, ChecklistRule
│       ├── schemas/
│       │   └── __init__.py              # Pydantic schemas
│       └── services/
│           ├── ocr/ocr_service.py       # OCR pipeline
│           ├── validation/validation_service.py  # Compliance engine
│           ├── ai/ai_service.py         # Claude AI
│           └── report/report_service.py # PDF generation
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                      # Router
│   │   ├── main.jsx
│   │   ├── index.css                    # Global styles
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── UploadPage.jsx
│   │   │   ├── ResultsPage.jsx
│   │   │   ├── HistoryPage.jsx
│   │   │   └── AdminPage.jsx
│   │   ├── components/common/
│   │   │   ├── Layout.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── services/api.js              # Axios API layer
│   │   └── store/authStore.js           # Zustand state
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── Dockerfile
│   └── nginx.conf
│
├── database/
│   ├── migrations/001_initial.py
│   └── seeds/checklist_rules.sql
│
├── docker-compose.yml
└── README.md
```

---

## Sri Lankan Regulations

The system validates against:

| Rule | Regulation Reference |
|------|---------------------|
| Product Name | SLS 1: Section 3.1 |
| Ingredients List | SLS 1: Section 3.2 |
| Net Weight (SI units) | SLS 1: Section 3.3 |
| Manufacturer Name & Address | SLS 1: Section 3.4 |
| Expiry & Manufacturing Date | SLS 1: Section 3.5 |
| Batch/Lot Number | SLS 1: Section 3.6 |
| Nutrition Information Panel | Food (Labelling) Reg. 2005 |
| **Trilingual (Sinhala/Tamil/English)** | Food (Labelling) Reg. 2005 |
| Allergen Warnings | SLS allergen labeling |

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `SECRET_KEY` | JWT signing secret (64+ chars) | Required |
| `ANTHROPIC_API_KEY` | Claude AI API key | Optional |
| `UPLOAD_DIR` | File upload directory | `./uploads` |
| `MAX_FILE_SIZE` | Max upload size (bytes) | `10485760` (10MB) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiry | `60` |

### AI Features (Optional)

Without `ANTHROPIC_API_KEY`, the system falls back to rule-based analysis (still fully functional). With a key, Claude generates:
- Professional compliance narrative
- Risk level assessment
- Market-specific recommendations for Sri Lanka

---

## Running Tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

---

## Academic / Project Notes

This system demonstrates:
- **Clean Architecture**: separation of concerns (OCR / Validation / AI / Report layers)
- **Production Patterns**: JWT auth, role-based access, async FastAPI, Docker
- **AI Integration**: LLM-powered analysis with graceful fallback
- **OCR Pipeline**: dual-engine with preprocessing and language detection
- **Regulatory Compliance**: domain-specific validation with traceable regulation references

Suitable as a **Final Year Project** and extensible to a full **SaaS product** with:
- Multi-tenant database isolation
- Stripe payment integration
- Batch processing with Celery
- Real-time notifications
- Mobile app (React Native)

---

## License

MIT License — Free to use for academic and commercial purposes.

---

*Built for Sri Lanka 🇱🇰 | Food Safety · Consumer Protection · Regulatory Compliance*
