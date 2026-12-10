# SmartCollege AI

**Multi-College AI Chatbot & Administrative Platform**

![React](https://img.shields.io/badge/React-18.3-149ECA?style=flat-square&logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?style=flat-square&logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688?style=flat-square&logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.0-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Render](https://img.shields.io/badge/Render-Blueprint-46E3B7?style=flat-square&logo=render&logoColor=111827)

SmartCollege AI is a full-stack multi-college student assistant pairing a public chatbot portal with a cookie-authenticated administrative console.

**Live Links:** [Student Portal](https://smartcollege-ai-frontend.onrender.com) · [Backend API](https://smartcollege-ai-backend.onrender.com) · [Swagger Docs](https://smartcollege-ai-backend.onrender.com/docs) · [Health Check](https://smartcollege-ai-backend.onrender.com/health)

---

## 1. Project Overview

Prospective and enrolled students often struggle to locate reliable admissions, fee, scholarship, hostel, and placement information scattered across institutional circulars and portals, while generic chatbots frequently hallucinate or blend details across colleges.

SmartCollege AI addresses this with four core guarantees:
- **Strict Per-College Isolation:** Scopes queries, FAQ browsing, and profiles strictly to the active institution across **15 registered colleges** (`college_001`–`college_015`), resetting conversation context when switching colleges (see [`docs/dataset_status.md`](docs/dataset_status.md) for college-level counts and the SAHE/PVPSIT non-merger policy).
- **Verification Transparency:** Backs `VERIFIED` answers across **316 FAQ records** (`246 VERIFIED`, `70 PENDING_VERIFICATION`) with official portal links and `last_verified` timestamps, while surfacing explicit `PENDING_VERIFICATION` notices when data is unconfirmed.
- **Decoupled NLP Classification:** Separates intent recognition (30 student intents) from institutional FAQ records so administrators can edit FAQs in real time without retraining the classifier.
- **Real-Time Administrative Governance:** Enables staff to curate colleges, FAQs, and student feedback immediately over `JsonDataStore` (`FAQ_BACKEND=json`) or optional PostgreSQL (`FAQ_BACKEND=postgres`).

---

## 2. Live Demo & Deployment

Deployed as a single multi-service Render Blueprint ([`render.yaml`](render.yaml)) combining a Python Web Service backend and a React Static Site frontend:

| Service | Live URL |
| :--- | :--- |
| **Frontend (Student Portal & Admin Console)** | https://smartcollege-ai-frontend.onrender.com |
| **Backend API** | https://smartcollege-ai-backend.onrender.com |
| **Swagger API Documentation** | https://smartcollege-ai-backend.onrender.com/docs |
| **Health Endpoint** | https://smartcollege-ai-backend.onrender.com/health |

> [!NOTE]
> Hosted on Render's free tier; idle services spin down automatically, so the first request after inactivity may take 30–60 seconds to wake.

---

## 3. Key Features

### Student Chatbot Portal (`/` and `/chat`)
- **Multi-College Switching & Scoped FAQ Explorer:** Switch across 15 institutions with automated context reset, suggested question chips, and a searchable per-college FAQ dialog.
- **NLP Intent Pipeline & Source Citations:** Character n-gram TF-IDF + Logistic Regression routes queries across 30 intents (`0.25` threshold, `97.35%` holdout accuracy) and attaches official source links and verification dates to confirmed answers.
- **Feedback, Voice & Export:** Supports thumbs-up/down ratings with structured issue reasons, `en-IN` Web Speech API voice input, `localStorage` chat history, clipboard/Web Share actions, and `.txt` / `.pdf` (`jsPDF`) exports.

### Administrative Console (`/admin` and `/admin/login`)
- **Live KPI Overview & College/FAQ Curation:** Track total/verified/pending counts per institution, manage college profiles with FAQ dependency checks, create/edit/search FAQs with duplicate (`409 Conflict`) protection, and toggle `VERIFIED` / `PENDING_VERIFICATION` states.
- **Feedback Triage & Hardened Session Security:** Manage student reports (`NEW`, `REVIEWED`, `RESOLVED`, `DISMISSED`), backed by `HttpOnly` JWT cookies, CSRF double-submit protection, rate limiting, and lazy session checks confined to `/admin/*` (details in [`docs/security_architecture.md`](docs/security_architecture.md)).

---

## 4. System Architecture

```mermaid
flowchart TD
    subgraph Client ["Frontend (React 18 + TypeScript + Vite)"]
        Portal["Student Portal (/ & /chat)"]
        AdminUI["Admin Console (/admin/login & /admin/*)"]
    end

    subgraph Backend ["FastAPI Backend (backend.app.main:app)"]
        CORS["CORS Middleware"]
        Public["Public API (/health, /api/colleges, /api/chat, /api/feedback)"]
        Auth["Auth Routes (/api/admin/auth/*)"]
        Guard["get_current_admin (HttpOnly Cookie / Bearer)"]
        AdminAPI["Protected Admin API (/api/admin/*)"]
    end

    subgraph Engine ["Services & NLP Pipeline"]
        Service["ChatbotService"]
        Classifier["IntentClassifier (TF-IDF + Logistic Regression)"]
        JsonStore["JsonDataStore (Default)"]
        PgStore["PostgresDataStore (Optional SQLAlchemy)"]
    end

    subgraph Storage ["Datasets & State Files"]
        Datasets["colleges.json, college_faq.json, student_intents.json"]
        Feedback["student_feedback.json"]
        Revoked["revoked_tokens.json"]
    end

    Portal --> CORS
    AdminUI --> CORS
    CORS --> Public
    CORS --> Auth
    CORS --> Guard
    Guard --> AdminAPI

    Public --> Service
    AdminAPI --> Service
    Service --> Classifier
    Service --> JsonStore
    Service -.-> PgStore

    JsonStore --> Datasets
    JsonStore --> Feedback
    Auth --> Revoked
    Guard --> Revoked
```

Requests pass through explicit origin-restricted `CORSMiddleware` to public student routes or `get_current_admin`-protected admin endpoints. `ChatbotService` coordinates 30-intent classification (`IntentClassifier`) with strict per-college FAQ lookup (`JsonDataStore`, or `PostgresDataStore` when `FAQ_BACKEND=postgres`), while authentication relies on `HttpOnly` cookies, `XSRF-TOKEN` double-submit protection, and persistent revocations in `revoked_tokens.json` (see [`docs/project_architecture.md`](docs/project_architecture.md) and [`docs/api_documentation.md`](docs/api_documentation.md)).

---

## 5. Technology Stack

| Category | Stack |
| :--- | :--- |
| **Frontend** | React `^18.3.1`, TypeScript `^5.6.3`, Vite `^5.4.10`, Material UI (`@mui/material` / `@mui/icons-material` `^6.1.6`), Emotion, React Router DOM `^6.28.0`, Axios `^1.7.7`, `jspdf ^4.2.1` |
| **Backend** | FastAPI `0.104.1`, Uvicorn `0.24.0`, Pydantic `2.12.5`, Pydantic-Settings `2.14.2` |
| **AI / Machine Learning** | Scikit-learn `1.9.0` (`TfidfVectorizer` `char_wb` `[3, 5]` + `LogisticRegression`), Joblib `1.5.3`, NumPy `2.5.1` |
| **Database & Persistence** | `JsonDataStore` atomic JSON files; prepared PostgreSQL ORM (`SQLAlchemy 2.0.51`, `psycopg2-binary 2.9.12`) |
| **Authentication & Security** | PyJWT `2.13.0` (`HS256`), Python stdlib `hashlib.pbkdf2_hmac` & `hmac`, `HttpOnly` / `SameSite` cookies, CSRF double-submit cookies, CORS middleware, `revoked_tokens.json` |
| **Testing & Deployment** | Pytest `9.1.1`, HTTPX `0.28.1`, Vitest `^2.1.4`, React Testing Library `^16.0.1`, `jsdom ^25.0.1`, Render Blueprint ([`render.yaml`](render.yaml)) |

---

## 6. Project Structure

```text
.
├── render.yaml                  # Render Blueprint (Python Web Service + Static Site)
├── backend/
│   ├── .env.example             # Backend environment template
│   ├── requirements.txt         # Pinned Python dependencies
│   ├── app/
│   │   ├── main.py              # FastAPI app factory, CORS & exception handlers
│   │   ├── data/                # student_feedback.json & revoked_tokens.json
│   │   ├── models/              # Joblib classifier, TF-IDF vectorizer & metadata
│   │   ├── routes/              # health, colleges, chat, feedback, admin_auth, admin
│   │   ├── services/            # ChatbotService, JsonDataStore, PostgresDataStore, IntentClassifier
│   │   └── utils/               # admin_auth, config, database, dependencies, schemas
│   └── tests/                   # 133 pytest unit & integration tests
├── dataset/
│   ├── raw/                     # Raw intents & legacy model artifacts
│   └── processed/               # colleges.json (15), college_faq.json (316), student_intents.json
├── docs/                        # Architecture, API, setup, dataset, security & test docs
└── frontend/
    ├── .env.example             # Frontend environment template
    ├── package.json             # NPM scripts & dependencies
    ├── vite.config.ts           # Vite & Vitest configuration
    ├── public/logos/            # Institution logos (college_001 to college_015)
    └── src/
        ├── components/          # ChatWindow, Sidebar, CollegeSelector & admin components
        ├── contexts/            # CollegeContext & AdminAuthContext
        ├── hooks/               # useChatSession & useVoiceRecognition
        ├── layouts/             # MainLayout (Student) & AdminLayout (Admin)
        ├── pages/               # LandingPage, ChatPage & Admin console pages
        ├── services/            # Axios client & API wrappers
        └── __tests__/           # 5 Vitest test files (33 tests)
```

---

## 7. Installation & Running Locally

### Prerequisites
- **Python:** `3.12+` (required by `numpy==2.5.1`; verified on `3.14.3`)
- **Node.js & npm:** Node `18+` or `20+` (verified on `24.13.0`)

### Setup (Windows PowerShell)

1. **Backend setup** from the repository root (see [`backend/.env.example`](backend/.env.example)):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r backend/requirements.txt
   Copy-Item backend/.env.example backend/.env
   ```
   Configure `backend/.env` with your own credentials (`ADMIN_USERNAME`, `ADMIN_PASSWORD`, `ADMIN_JWT_SECRET`, `FAQ_BACKEND=json`, `CONFIDENCE_THRESHOLD=0.25`). Generate a 64-character hex secret with:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **Frontend setup** inside `frontend/` (see [`frontend/.env.example`](frontend/.env.example)):
   ```powershell
   cd frontend
   npm install
   Copy-Item .env.example .env
   ```
   Ensure `frontend/.env` points to the local API (`VITE_API_BASE_URL=http://127.0.0.1:8000`).

### Run Both Servers

- **Terminal 1 — Backend (from repository root):**
  ```powershell
  python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
  ```
  Available at `http://127.0.0.1:8000/` (`/docs` for Swagger UI, `/health` for readiness).

- **Terminal 2 — Frontend (from `frontend/`):**
  ```powershell
  cd frontend
  npm run dev
  ```
  Available at `http://127.0.0.1:5173/` (`/chat` for chatbot, `/admin/login` and `/admin` for admin console).

For environment details and troubleshooting, see [`docs/setup_guide.md`](docs/setup_guide.md).

---

## 8. Testing Summary

```powershell
# Backend test suite (from repository root)
python -m pytest backend/tests -v

# Frontend test suite (from frontend/)
cd frontend
npm test
# Sequential run for memory-constrained Windows environments:
npx vitest run --no-file-parallelism

# Frontend production build (from frontend/)
npm run build
```

Previously verified results on the current codebase (not rerun during this documentation update; see [`docs/testing_summary.md`](docs/testing_summary.md)):
- **Backend:** **133 passed, 0 failed** (`4.50s`).
- **Frontend:** **33 passed, 0 failed** across 5 test files.
- **Production Build (`tsc -b && vite build`):** Successful, **1457 modules transformed**, **0 compiler errors**, output in `frontend/dist/`.

---

## 9. Documentation Index

- [`docs/api_documentation.md`](docs/api_documentation.md) — REST API endpoints, request/response schemas & error codes
- [`docs/dataset_report.md`](docs/dataset_report.md) — Raw intent dataset validation report (`intents.json`)
- [`docs/dataset_status.md`](docs/dataset_status.md) — 15-college dataset counts, verification scope, non-merger policy & breakdown table
- [`docs/security_architecture.md`](docs/security_architecture.md) — Authentication, `HttpOnly` cookies, CSRF double-submit, CORS & revocation design
- [`docs/project_architecture.md`](docs/project_architecture.md) — Multi-tier system architecture & request flow
- [`docs/setup_guide.md`](docs/setup_guide.md) — Installation, environment configuration & troubleshooting
- [`docs/testing_summary.md`](docs/testing_summary.md) — Testing matrix, verification coverage & quality metrics
- [`docs/full_integration_testing_report.md`](docs/full_integration_testing_report.md) — Integration, CORS & security audit report
- [`docs/phase5_final_review_report.md`](docs/phase5_final_review_report.md) — Phase 5 UI polish & dependency review report
