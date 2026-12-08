# SmartCollege AI — Multi-College Student Chatbot & Administrative Platform

SmartCollege AI is a full-stack web platform designed to streamline student query resolution across multiple higher education institutions. It pairs an AI-powered conversational chatbot for students—featuring **strict per-college data isolation**, **source-cited verified answers**, and transparent **`PENDING_VERIFICATION`** notices—with a cookie-authenticated **Administrative Management Console** for live college profile, FAQ, and feedback curation.

---

## Live Demo & Deployment

Deployed on Render via a single root Blueprint ([`render.yaml`](render.yaml)):

- **Frontend (Student Portal & Admin Console):** https://smartcollege-ai-frontend.onrender.com
- **Backend API:** https://smartcollege-ai-backend.onrender.com
- **Interactive Swagger API Docs:** https://smartcollege-ai-backend.onrender.com/docs
- **Health Check Endpoint:** https://smartcollege-ai-backend.onrender.com/health

> [!NOTE]
> Free-tier Render services spin down after inactivity, so the first request after idle may take ~30–60 seconds to wake.

---

## 1. Problem Statement

Prospective and enrolled college students frequently face friction when searching for institutional details:
- Admissions, fee structures, hostel details, scholarships, and placement data are scattered across PDFs, circulars, and separate college portals.
- Generic chatbots frequently hallucinate or blend information across institutions.
- Maintaining accurate institutional knowledge requires an administrative workflow to audit, update, and toggle FAQ verification states (`VERIFIED` vs `PENDING_VERIFICATION`) without retraining NLP models.

---

## 2. Project Objectives

1. **Strict Multi-College Isolation:** Ensure query responses and institutional records for different colleges (`college_001`–`college_015`) never blend or leak across college boundaries.
2. **Verification Transparency:** Back `VERIFIED` answers with official institutional source links and verification dates, while explicitly surfacing `PENDING_VERIFICATION` notices where information is unconfirmed.
3. **Decoupled ML Intent Pipeline:** Classify student intent independently of FAQ text so administrators can add or edit FAQs immediately without retraining the classifier.
4. **Cookie-Based Administrative Governance:** Protect admin endpoints with PBKDF2-HMAC-SHA256 password verification, signed HS256 JWTs stored in `HttpOnly` cookies, CSRF double-submit token support, and persistent server-side token revocation.
5. **Real-Time Data Reactivity:** Reflect admin updates to colleges, FAQs, and student feedback immediately when backed by `JsonDataStore` (`FAQ_BACKEND=json`) or optional PostgreSQL (`FAQ_BACKEND=postgres`).

---

## 3. Main Features

### 3.1 Student Chatbot Portal (`/` & `/chat`)
- **Institution Switcher:** Switch between 15 registered Andhra Pradesh colleges (`college_001`–`college_015`) with automatic conversation context reset to maintain strict isolation.
- **Natural Language Understanding:** Pre-trained Scikit-learn character n-gram TF-IDF + Logistic Regression pipeline classifying queries across 30 intents.
- **Source Citations:** Clickable official portal links and `last_verified` timestamps on verified answers.
- **Student Answer Feedback:** Thumbs up / thumbs down controls, structured issue reasons (`Incorrect answer`, `Outdated information`, `Irrelevant answer`, `Incomplete answer`, `Other`), optional comments, and duplicate-prevention per session + message (`POST /api/feedback`).
- **Chat Sharing & Multi-Format Export:** Copy individual answers with citations, copy full transcripts, use Web Share API with clipboard fallback, or export conversations as `.txt` or styled `.pdf` (`jspdf`).
- **Exploratory Chips & Scoped FAQ Browser:** Suggested question chips and a searchable modal showing all FAQs scoped to the selected college.
- **Voice Input & Chat History:** Web Speech API (`en-IN` default) and client-side `localStorage` conversation persistence.

### 3.2 Administrator Management Console (`/admin`)
- **Admin Sign-In (`/admin/login`):** Dedicated sign-in page; public routes `/` and `/chat` never fire `/api/admin/auth/me` or expose admin auth errors to students, while `/admin/*` routes verify the active session via `AdminProtectedRoute` before rendering.
- **Dashboard Overview (`/admin`):** Live KPI summary cards (total colleges, total FAQs, verified count, pending count) and an institutional verification breakdown table.
- **College Management (`/admin/colleges`):** Searchable institutional profiles, creation modal, metadata editing, and safe deletion blocking deletion while FAQs remain linked.
- **FAQ Management (`/admin/faqs`):** Filterable and searchable table across college, category, and verification status, with one-click verification toggling, duplicate detection (`409 Conflict`), and deletion confirmation.
- **Feedback Management (`/admin/feedback`):** Satisfaction metrics, filterable feedback table, Q&A modal inspection, and four-state workflow (`NEW`, `REVIEWED`, `RESOLVED`, `DISMISSED`) with internal notes.

---

## 4. Supported Institutions & Dataset Status

SmartCollege AI tracks **15 colleges** (`college_001`–`college_015`) and **316 FAQ records** (**246 `VERIFIED`**, **70 `PENDING_VERIFICATION`**) in [`dataset/processed/colleges.json`](dataset/processed/colleges.json) and [`dataset/processed/college_faq.json`](dataset/processed/college_faq.json).

> [!IMPORTANT]
> **Verification Status Scope:** Not all institutional datasets have complete verified coverage. Per-FAQ records remain explicitly tagged as `VERIFIED` or `PENDING_VERIFICATION`: `college_001` has a `PARTIALLY_VERIFIED` profile (`15` verified / `15` pending), `college_002`–`college_010` each have `30` FAQs with `2`–`10` pending records, and `college_011`–`college_015` currently contain starter verified sets (`2`–`4` FAQs each).

| ID | Code | Institution Name | Location | Verified FAQs | Pending FAQs | Total FAQs |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `college_001` | `NRIU` | NRI University | Agiripalli, Vijayawada Rural, AP | 15 | 15 | 30 |
| `college_002` | `SRMAP` | SRM University-AP | Neerukonda, Mangalagiri, AP | 23 | 7 | 30 |
| `college_003` | `KLU` | KL Deemed to be University | Vaddeswaram, Guntur District, AP | 28 | 2 | 30 |
| `college_004` | `SAHE` | Siddhartha Academy of Higher Education | Kanuru, Vijayawada, AP | 25 | 5 | 30 |
| `college_005` | `PVPSIT` | Prasad V Potluri Siddhartha Institute of Technology | Kanuru, Vijayawada, AP | 26 | 4 | 30 |
| `college_006` | `ALIET` | Andhra Loyola Institute of Engineering and Technology | Vijayawada, AP | 20 | 10 | 30 |
| `college_007` | `SRKIT` | SRK Institute of Technology | Vijayawada, AP | 24 | 6 | 30 |
| `college_008` | `PSCMR` | Potti Sriramulu Chalavadi Mallikarjuna Rao College of Engineering and Technology | Vijayawada, AP | 23 | 7 | 30 |
| `college_009` | `DIET` | Dhanekula Institute of Engineering and Technology | Vijayawada, AP | 24 | 6 | 30 |
| `college_010` | `VIKAS` | Vikas College of Engineering and Technology | Vijayawada, AP | 22 | 8 | 30 |
| `college_011` | `MVRCOE` | MVR College of Engineering | Vijayawada, AP | 4 | 0 | 4 |
| `college_012` | `VITW` | VITW College of Engineering and Technology | Vijayawada, AP | 4 | 0 | 4 |
| `college_013` | `RKCE` | RK College of Engineering | Vijayawada, AP | 3 | 0 | 3 |
| `college_014` | `PPDV` | PPDV College of Engineering and Technology | Vijayawada, AP | 2 | 0 | 2 |
| `college_015` | `URCET` | Usha Rama College of Engineering and Technology | Vijayawada, AP | 3 | 0 | 3 |

> [!NOTE]
> **SAHE and PVPSIT Non-Merger Guarantee:** Although SAHE (`college_004`) and PVPSIT (`college_005`) share historical roots with the Siddhartha Academy sponsoring body in Vijayawada, they operate as independent institutions (`siddhartha.edu.in` vs. `pvpsiddhartha.ac.in`) with strictly isolated profiles, datasets, and queries.

---

## 5. Authentication & Security Architecture

Admin authentication is implemented in [`backend/app/routes/admin_auth.py`](backend/app/routes/admin_auth.py), [`backend/app/utils/admin_auth.py`](backend/app/utils/admin_auth.py), [`frontend/src/services/api.ts`](frontend/src/services/api.ts), [`frontend/src/services/adminService.ts`](frontend/src/services/adminService.ts), and [`frontend/src/contexts/AdminAuthContext.tsx`](frontend/src/contexts/AdminAuthContext.tsx):

- **Password Verification & Secret Strength:** Admin login validates passwords against `ADMIN_PASSWORD` or salted `ADMIN_PASSWORD_HASH` (`pbkdf2_sha256` via `hashlib.pbkdf2_hmac` with constant-time `hmac.compare_digest`). Signing requires `ADMIN_JWT_SECRET` of at least 32 characters (`HS256`). Login rate limiting allows at most 5 failed attempts per minute per client IP.
- **`HttpOnly` Cookie Session Delivery:** On login (`POST /api/admin/auth/login`), the backend issues the signed JWT in an `HttpOnly` `access_token` cookie (not stored in `localStorage` or attached as a Bearer header by the frontend). The frontend Axios client sends `withCredentials: true`.
- **Production Cross-Origin Cookies & CORS:** When `PRODUCTION=true`, both `access_token` (`HttpOnly`) and `XSRF-TOKEN` cookies are set with `Secure=True` and `SameSite=None` (locally `Secure=False`, `SameSite=Lax`) so authenticated requests work across the deployed `smartcollege-ai-frontend.onrender.com` and `smartcollege-ai-backend.onrender.com` origins. CORS (`backend/app/main.py`) restricts `allow_origins` to explicit localhost origins and `https://smartcollege-ai-frontend.onrender.com` (never `*`) with `allow_credentials=True` and explicit `allow_headers` including `Content-Type`, `Authorization`, `X-XSRF-TOKEN`, and `Accept`.
- **CSRF Double-Submit Protection:** Login sets a readable `XSRF-TOKEN` cookie and the frontend Axios instance configures `withXSRFToken: true` to echo `X-XSRF-TOKEN`; `csrf_protect` in `backend/app/utils/admin_auth.py` implements matching double-submit validation.
- **Protected Admin Routes & Lazy Session Checks:** Protected admin endpoints (`/api/admin/stats`, `/api/admin/faqs/*`, `/api/admin/colleges/*`, `/api/admin/feedback/*`) require `get_current_admin`. `POST /api/admin/auth/login` is public and does not require an existing session, while `GET /api/admin/auth/me` and `POST /api/admin/auth/logout` require `get_current_admin` and use the documented `HttpOnly` `access_token` cookie / `HTTPBearer` authentication behavior. On the frontend, public student routes `/` and `/chat` do not trigger unnecessary admin session checks (`AdminAuthContext` only invokes `GET /api/admin/auth/me` via `AdminProtectedRoute` on `/admin/*` routes).
- **Persistent Token Revocation:** `POST /api/admin/auth/logout` revokes the active JWT (from either `Authorization` header or `access_token` cookie) in `PersistentTokenRevocationStore` (`backend/app/data/revoked_tokens.json`), prunes expired entries on load, and clears both cookies with matching security attributes.

---

## 6. Technology Stack

### Frontend ([`frontend/package.json`](frontend/package.json))
- **Framework:** React `^18.3.1` (`react-dom ^18.3.1`) with TypeScript `^5.6.3`
- **Build Tool:** Vite `^5.4.10` (`@vitejs/plugin-react ^4.3.3`)
- **UI Library:** Material UI `@mui/material ^6.1.6`, `@mui/icons-material ^6.1.6`, Emotion (`@emotion/react ^11.13.3`, `@emotion/styled ^11.13.0`)
- **Routing:** React Router DOM `^6.28.0` (`BrowserRouter`)
- **HTTP Client:** Axios `^1.7.7` (`withCredentials: true`, `withXSRFToken: true`)
- **PDF Export:** `jspdf ^4.2.1`
- **Testing:** Vitest `^2.1.4`, Testing Library (`@testing-library/react ^16.0.1`, `@testing-library/jest-dom ^6.6.3`, `@testing-library/user-event ^14.5.2`), `jsdom ^25.0.1`

### Backend ([`backend/requirements.txt`](backend/requirements.txt))
- **Framework & ASGI Server:** FastAPI `0.104.1`, Uvicorn `0.24.0`
- **Validation & Settings:** Pydantic `2.12.5`, Pydantic-Settings `2.14.2`
- **Auth & Security:** PyJWT `2.13.0`, Python stdlib `hashlib.pbkdf2_hmac` + `hmac`
- **Data Persistence:** `JsonDataStore` with atomic file writes (`dataset/processed/*.json`, `backend/app/data/*.json`); prepared PostgreSQL ORM (`SQLAlchemy 2.0.51`, `psycopg2-binary 2.9.12`)
- **Testing:** Pytest `9.1.1`, HTTPX `0.28.1`

### Machine Learning & NLP ([`backend/app/models/model_metadata.json`](backend/app/models/model_metadata.json))
- **Vectorization:** Scikit-learn `1.9.0` `TfidfVectorizer` (`analyzer="char_wb"`, `ngram_range=[3, 5]`, `sublinear_tf=True`)
- **Classifier:** Multi-class `LogisticRegression` (`C=10.0`, `max_iter=1000`) across **30 intents** (564 samples; `0.25` default confidence threshold; `97.35%` holdout accuracy)
- **Serialization:** Joblib `1.5.3`, NumPy `2.5.1`

---

## 7. System Architecture

```mermaid
flowchart TD
    subgraph Client ["Frontend (React 18 + TypeScript + Vite)"]
        UI_Landing["Landing Page (/)"]
        UI_Chat["Student Chatbot (/chat)"]
        UI_AdminLogin["Admin Sign-In (/admin/login)"]
        UI_AdminDash["Admin Console (/admin/*)"]
    end

    subgraph API ["FastAPI Backend (backend.app.main:app)"]
        CORS["CORS Middleware (Explicit Origins + Credentials)"]
        AuthGuard["get_current_admin (HttpOnly Cookie / Bearer)"]
        RouteHealth["GET /health & GET /"]
        RouteColleges["/api/colleges/* (Public)"]
        RouteChat["POST /api/chat (Public)"]
        RouteFeedback["POST /api/feedback (Public)"]
        RouteAdminAuth["/api/admin/auth/*"]
        RouteAdmin["/api/admin/* (Protected)"]
    end

    subgraph ML ["NLP Classification Pipeline"]
        TFIDF["TF-IDF Vectorizer (char_wb 3-5)"]
        Classifier["Logistic Regression (30 Intents)"]
        Threshold["Confidence Gate (theta = 0.25)"]
    end

    subgraph Data ["JSON Persistence & Security State"]
        JSON_Colleges["colleges.json (15 Profiles)"]
        JSON_FAQ["college_faq.json (316 Records)"]
        JSON_Feedback["student_feedback.json"]
        Revocation["revoked_tokens.json (Persistent Blacklist)"]
    end

    UI_Landing --> RouteColleges
    UI_Landing --> RouteHealth
    UI_Chat --> RouteChat
    UI_Chat --> RouteColleges
    UI_Chat --> RouteFeedback
    UI_AdminLogin --> RouteAdminAuth
    UI_AdminDash --> RouteAdminAuth
    UI_AdminDash --> AuthGuard
    AuthGuard --> RouteAdmin

    RouteChat --> ML
    ML --> RouteChat

    RouteChat --> JSON_FAQ
    RouteColleges --> JSON_Colleges
    RouteFeedback --> JSON_Feedback
    RouteAdmin --> JSON_FAQ
    RouteAdmin --> JSON_Colleges
    RouteAdmin --> JSON_Feedback
    RouteAdminAuth --> Revocation
    AuthGuard --> Revocation
```

---

## 8. Folder Structure

```text
.
├── .gitignore
├── README.md
├── render.yaml                          # Render Blueprint (Python Web Service + Static Site)
├── backend/
│   ├── .env.example                     # Backend environment template
│   ├── requirements.txt                 # Pinned Python dependencies
│   ├── app/
│   │   ├── main.py                      # FastAPI entry point, CORS & exception handlers
│   │   ├── data/                        # student_feedback.json & revoked_tokens.json
│   │   ├── models/                      # Pre-trained Joblib classifier, TF-IDF & metadata
│   │   ├── routes/                      # health, colleges, chat, feedback, admin_auth, admin
│   │   ├── services/                    # ChatbotService, JsonDataStore, PostgresDataStore, IntentClassifier
│   │   └── utils/                       # admin_auth, config, database, dependencies, schemas
│   └── tests/                           # 133 pytest unit & integration tests
├── dataset/
│   ├── raw/                             # Raw intents & legacy model artifacts
│   └── processed/                       # 15 colleges.json, 316 college_faq.json, student_intents.json
├── docs/                                # Architecture, API, setup, audit & testing reports
└── frontend/
    ├── .env.example                     # Frontend environment template
    ├── package.json                     # NPM scripts & dependencies
    ├── vite.config.ts                   # Vite & Vitest configuration
    ├── public/logos/                    # Official logos for college_001 to college_015
    └── src/
        ├── components/                  # ChatWindow, Sidebar, CollegeSelector, Admin components
        ├── contexts/                    # CollegeContext, AdminAuthContext
        ├── hooks/                       # useChatSession, useVoiceRecognition
        ├── layouts/                     # MainLayout (Student), AdminLayout (Admin)
        ├── pages/                       # LandingPage, ChatPage, Admin pages
        ├── services/                    # Axios client & API service wrappers
        └── __tests__/                   # 5 Vitest test files (33 tests)
```

---

## 9. Installation & Setup Instructions

### Prerequisites
- **Python:** `3.12+` (dependencies pin `numpy==2.5.1` requiring Python `>=3.12`; verified on Python `3.14.3`)
- **Node.js & npm:** Node `18+` or `20+` (verified on Node `24.13.0`)

### Step 1: Backend Setup (PowerShell from repository root)

1. Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r backend/requirements.txt
   ```
3. Create your local environment file from the template:
   ```powershell
   Copy-Item backend/.env.example backend/.env
   ```
   Edit `backend/.env` with your own values (never commit `backend/.env`):
   ```env
   FAQ_BACKEND=json
   CONFIDENCE_THRESHOLD=0.25
   ADMIN_USERNAME=<choose-admin-username>
   ADMIN_PASSWORD=<strong-password-min-12-chars>
   ADMIN_JWT_SECRET=<64-hex-char-secret>
   ```
   Generate a secure 64-character hex JWT secret:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

### Step 2: Frontend Setup

1. Move into `frontend/` and install dependencies:
   ```powershell
   cd frontend
   npm install
   ```
2. Create `frontend/.env` from the template:
   ```powershell
   Copy-Item .env.example .env
   ```
   Confirm `frontend/.env` sets the local backend URL:
   ```env
   VITE_API_BASE_URL=http://127.0.0.1:8000
   ```

---

## 10. Running the Application Locally

Run both servers from separate terminals:

### Terminal 1 — Backend (FastAPI, from repository root)
```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- **API Root:** `http://127.0.0.1:8000/`
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

### Terminal 2 — Frontend (React + Vite, from `frontend/`)
```powershell
cd frontend
npm run dev
```
- **Student Portal:** `http://127.0.0.1:5173/` and `http://127.0.0.1:5173/chat`
- **Admin Sign-In:** `http://127.0.0.1:5173/admin/login`
- **Admin Console:** `http://127.0.0.1:5173/admin`

---

## 11. API Overview

| Method | Endpoint | Access | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | API root metadata and primary endpoint links |
| `GET` | `/health` | Public | Classifier readiness, active FAQ backend, and college count |
| `GET` | `/api/colleges` | Public | List all 15 registered colleges with FAQ verification counts |
| `POST` | `/api/colleges/select` | Public | Validate and switch active college with context reset |
| `GET` | `/api/colleges/{college_id}` | Public | Retrieve full profile details for one college |
| `GET` | `/api/colleges/{college_id}/faqs` | Public | Retrieve strictly college-scoped FAQs with optional filters |
| `POST` | `/api/chat` | Public | Classify intent and return verified FAQ or pending notice |
| `POST` | `/api/feedback` | Public | Submit or update student feedback on a chatbot response |
| `POST` | `/api/admin/auth/login` | Public | Authenticate admin and issue `HttpOnly` JWT + `XSRF-TOKEN` cookies |
| `GET` | `/api/admin/auth/me` | Admin Auth (Cookie / Bearer) | Validate active session and return admin identity |
| `POST` | `/api/admin/auth/logout` | Admin Auth (Cookie / Bearer) | Revoke active JWT persistently and clear auth cookies |
| `GET` | `/api/admin/stats` | Admin Auth (Cookie / Bearer) | Aggregate dashboard statistics across 15 colleges and 316 FAQs |
| `GET` | `/api/admin/faqs` | Admin Auth (Cookie / Bearer) | List and filter FAQs by college, category, status, or keyword |
| `GET` | `/api/admin/faqs/{faq_id}` | Admin Auth (Cookie / Bearer) | Retrieve a single FAQ record by ID |
| `POST` | `/api/admin/faqs` | Admin Auth (Cookie / Bearer) | Create a new FAQ record (with duplicate detection) |
| `PUT` | `/api/admin/faqs/{faq_id}` | Admin Auth (Cookie / Bearer) | Update an existing FAQ record |
| `PATCH` | `/api/admin/faqs/{faq_id}/verification` | Admin Auth (Cookie / Bearer) | Toggle FAQ verification between `VERIFIED` and `PENDING_VERIFICATION` |
| `DELETE` | `/api/admin/faqs/{faq_id}` | Admin Auth (Cookie / Bearer) | Delete an FAQ record |
| `GET` | `/api/admin/colleges` | Admin Auth (Cookie / Bearer) | List colleges for administrative management |
| `GET` | `/api/admin/colleges/{college_id}` | Admin Auth (Cookie / Bearer) | Retrieve full institutional profile for admin editing |
| `POST` | `/api/admin/colleges` | Admin Auth (Cookie / Bearer) | Register a new college profile |
| `PUT` | `/api/admin/colleges/{college_id}` | Admin Auth (Cookie / Bearer) | Update college metadata and institutional fields |
| `DELETE` | `/api/admin/colleges/{college_id}` | Admin Auth (Cookie / Bearer) | Delete college (blocked if FAQs remain attached) |
| `GET` | `/api/admin/feedback/stats` | Admin Auth (Cookie / Bearer) | Feedback totals, positive percentage, and breakdowns |
| `GET` | `/api/admin/feedback` | Admin Auth (Cookie / Bearer) | Paginated, filterable student feedback records |
| `PATCH` | `/api/admin/feedback/{feedback_id}` | Admin Auth (Cookie / Bearer) | Update feedback review status and internal admin notes |

---

## 12. Testing & Verification

### Backend Tests (Pytest, from repository root)
```powershell
python -m pytest backend/tests -v
```
*Latest verified result: **133 passed, 0 failed** (`4.50s`).*

### Frontend Tests (Vitest, from `frontend/`)
```powershell
cd frontend
npm test
```
*For memory-constrained Windows environments, run sequentially:*
```powershell
npx vitest run --no-file-parallelism
```
*Latest verified result: **33 passed, 0 failed across 5 test files**.*

### Production Frontend Build (from `frontend/`)
```powershell
cd frontend
npm run build
```
*Latest verified result (`tsc -b && vite build`): **0 compiler errors**, production bundle built in `frontend/dist/` (`1457` modules transformed).*

---

## 13. Documentation Index

- [`docs/project_architecture.md`](docs/project_architecture.md) — Architectural guide & data flow
- [`docs/setup_guide.md`](docs/setup_guide.md) — Developer installation, environment variables & troubleshooting
- [`docs/api_documentation.md`](docs/api_documentation.md) — REST API reference, schemas & error codes
- [`docs/testing_summary.md`](docs/testing_summary.md) — Testing matrix and quality metrics
- [`docs/full_integration_testing_report.md`](docs/full_integration_testing_report.md) — Integration, CORS, and security audit report
- [`docs/phase5_final_review_report.md`](docs/phase5_final_review_report.md) — Phase 5 UI review & readiness report
