# BFSI Recovery Management Platform

A full-stack loan recovery management system for banks and financial institutions. Combines **ML-based default prediction** with **RAG-powered recovery recommendations** to help collection teams prioritize and strategize loan recovery.

---

## Architecture

```
recover_ai/
├── backend/                  # FastAPI backend (Python)
│   ├── app/
│   │   ├── main.py           # App entry point, router registration
│   │   ├── config.py         # Pydantic settings
│   │   ├── database.py       # SQLAlchemy engine (SQLite)
│   │   ├── dependencies.py   # JWT auth, role-based access
│   │   ├── models/           # SQLAlchemy ORM models
│   │   │   ├── employee.py   # Admin, Manager, Recovery Agent
│   │   │   ├── customer.py   # Customer profiles
│   │   │   └── loan.py       # Loan records (40+ financial fields)
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── routers/          # API route handlers
│   │   │   ├── auth.py       # Login / logout / token
│   │   │   ├── admin.py      # Admin & manager CRUD
│   │   │   ├── manager.py    # Recovery agent & customer CRUD
│   │   │   ├── loan.py       # Loan CRUD
│   │   │   ├── rag.py        # RAG recommendations & policy management
│   │   │   └── ml.py         # ML default prediction
│   │   ├── services/         # Business logic
│   │   │   ├── rag_service.py    # Loan → RAG pipeline
│   │   │   └── ml_service.py     # XGBoost prediction service
│   │   └── rag/              # RAG engine module
│   │       ├── rag_engine.py     # Core engine (ingest, recommend)
│   │       ├── vectorstore.py    # ChromaDB wrapper
│   │       ├── prompts.py        # LLM prompts & DPD mapping
│   │       ├── mapper.py         # Column name mapper
│   │       ├── sanitize.py       # PII stripping
│   │       ├── response_parser.py # LLM output → structured sections
│   │       ├── pdf_loader.py     # PDF text extraction
│   │       ├── cache.py          # In-memory response cache
│   │       └── config.py         # RAG configuration
│   └── requirements.txt
├── frontend/                 # React + Vite frontend
│   └── src/
│       ├── pages/            # Admin, Manager, Recovery Agent views
│       ├── services/         # API client (axios)
│       └── context/          # Auth context
├── ml_model_loading/         # ML model artifacts
│   ├── models/               # XGBoost model, preprocessor, threshold
│   └── predict.py            # Standalone prediction script
├── policies/                 # Bank policy PDFs for RAG
├── chroma_db/                # ChromaDB vector store (auto-created)
└── scripts/                  # Utility scripts
    ├── create_sample_policies.py
    └── evaluate_rag.py
```

---

## Key Features

### Role-Based Access Control
- **Admin** — Manages admins, managers, and policy documents
- **Manager** — Manages recovery agents, customers, loans; runs predictions and recommendations
- **Recovery Agent** — Views assigned loans and recovery recommendations

### ML Default Prediction (`/api/ml/`)
- XGBoost model trained on Lending Club dataset
- Predicts loan default probability with calibrated threshold
- Single loan and batch prediction endpoints
- Auto-saves score and recommendation (AI agent / Human agent) to DB

### RAG Recovery Recommendations (`/api/rag/`)
- Ingests bank policy PDFs into ChromaDB vector store
- Retrieves relevant policy sections for each defaulter profile
- Generates structured recommendations via LLM (Gemini / OpenAI / Ollama)
- 9-section output: status summary, DPD bucket, risk level, strategy, channels, escalation, settlement, reasoning, regulatory notes
- PII sanitization before any LLM call
- Response caching to avoid redundant LLM calls
- Auto-ingests policies on first startup

### Loan Management (`/api/manager/loans`)
- Full CRUD with auto-computed engineered features
- 40+ financial fields matching Lending Club dataset schema
- Integrated with ML and RAG pipelines

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+ (for frontend)

### Backend Setup

```bash
cd backend

# Create .env from template
cp .env.example .env
# Edit .env: set JWT_SECRET_KEY and GOOGLE_API_KEY

# Install dependencies
pip install -r requirements.txt

# (Optional) Generate sample policy PDFs
cd ../scripts && python create_sample_policies.py && cd ../backend

# Start the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.
Interactive docs at `http://localhost:8000/docs`.

### Frontend Setup

```bash
cd frontend

# Create .env
cp .env.example .env
# Set VITE_API_BASE_URL=http://localhost:8000

npm install
npm run dev
```

The frontend will be available at `http://localhost:5173`.

---

## API Overview

| Group | Method | Endpoint | Access |
|---|---|---|---|
| **Auth** | POST | `/api/auth/login` | Public |
| | POST | `/api/auth/logout` | Authenticated |
| | GET | `/api/auth/me` | Authenticated |
| **Admin** | POST | `/api/admin/admins` | Admin |
| | POST | `/api/admin/managers` | Admin |
| **Manager** | POST | `/api/manager/agents` | Manager |
| | POST | `/api/manager/customers` | Manager |
| **Loans** | POST | `/api/manager/loans` | Manager |
| | GET | `/api/manager/loans` | Manager |
| | GET | `/api/manager/loans/{id}` | Manager |
| | PUT | `/api/manager/loans/{id}` | Manager |
| | DELETE | `/api/manager/loans/{id}` | Manager |
| **ML** | POST | `/api/ml/predict/{loan_id}` | Manager |
| | POST | `/api/ml/predict/batch/customer/{id}` | Manager |
| **RAG** | POST | `/api/rag/recommend/{loan_id}` | Manager, Agent |
| | POST | `/api/rag/policies/ingest` | Admin |
| | POST | `/api/rag/policies/ingest-all` | Admin |
| | POST | `/api/rag/policies/replace` | Admin |
| | GET | `/api/rag/policies` | Manager, Agent |
| | GET | `/api/rag/store-info` | Admin |

---

## Pipeline Flow

```
1. Manager creates a Loan
       ↓
2. ML Prediction (/api/ml/predict/{loan_id})
   → XGBoost scores default probability
   → Saves score + recommendation (AI/Human agent)
       ↓
3. RAG Recommendation (/api/rag/recommend/{loan_id})
   → Maps loan fields to Lending Club format
   → Strips PII (name, phone, email, etc.)
   → Retrieves relevant bank policies from ChromaDB
   → Sends customer profile + policies to LLM
   → Returns structured recovery strategy
       ↓
4. Recovery Agent acts on the recommendation
```

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `JWT_SECRET_KEY` | Yes | — | Secret for JWT token signing |
| `DATABASE_URL` | No | `sqlite:///./database/bfsi.db` | Database connection string |
| `GOOGLE_API_KEY` | For RAG | — | Google Gemini API key |
| `LLM_PROVIDER` | No | `google` | `google`, `openai`, or `ollama` |
| `LLM_MODEL` | No | `gemini-3.6-flash` | Model name for the chosen provider |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | Sentence-transformers model |
| `CACHE_ENABLED` | No | `true` | Enable response caching |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | FastAPI, SQLAlchemy, Pydantic |
| **Frontend** | React, Vite, Axios |
| **Database** | SQLite |
| **ML Model** | XGBoost, scikit-learn |
| **RAG** | ChromaDB, sentence-transformers, LangChain text splitters |
| **LLM** | Google Gemini (default), OpenAI, Ollama |
| **PDF Processing** | PyMuPDF |
| **Auth** | JWT (python-jose), Argon2 password hashing |