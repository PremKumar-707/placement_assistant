<<<<<<< HEAD
# AI-Based Placement Training App (PlaceAI)

A full-stack placement preparation application built with **FastAPI + SQLAlchemy + SQLite** on the backend and **React + TypeScript + Vite** on the frontend.

## Features

- **Authentication & Dashboard:** Secure student registration/login (salted `scrypt` password hashing + HS256 bearer tokens), personalized placement readiness index, module completion tracking, recent activity feed, and AI-generated next-step recommendations.
- **Aptitude Training:** 15 seeded questions across Quantitative, Logical Reasoning, and Verbal Ability with topic/difficulty filters, per-question timer, instant explanations, accuracy stats, and attempt history.
- **Group Discussion (GD) Practice:** 8 placement GD topics with talking points, text + optional browser voice dictation input, and 7-dimension rubric evaluation (communication, fluency, grammar, vocabulary, confidence, content relevance, participation).
- **Programming Lab:** 8 Python coding challenges (Easy/Medium) with a built-in code editor, hints, isolated subprocess execution (3s timeout), per-test-case pass/fail diffs, runtime/memory metrics, and submission history.
- **HR Interview Coach:** 12 seeded behavioral, situational, general, leadership, and technical HR questions with coaching tips and STAR-method scoring feedback.

## Project Structure

```text
placement_assistant-/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup table creation & seeding
│   │   ├── database.py          # SQLite engine & session setup (DATABASE_URL overridable)
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic v2 request/response schemas
│   │   ├── security.py          # Password hashing & JWT bearer token auth (stdlib)
│   │   ├── ai_service.py        # GD evaluator, HR STAR evaluator, Python code runner
│   │   ├── seed.py              # Idempotent seed data for all 4 modules
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── auth.py          # Register, login, profile, dashboard aggregation
│   │       ├── aptitude.py
│   │       ├── gd.py
│   │       ├── programming.py
│   │       └── hr_interview.py
│   ├── requirements.txt
│   └── run.py
└── client/
    ├── vite.config.ts           # Dev server proxy (/api -> http://127.0.0.1:8000)
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── index.css
        ├── api/                 # Typed API client wrappers
        ├── pages/               # LoginPage, RegisterPage, DashboardPage
        └── components/          # Dashboard, Aptitude, GD, Programming, HR modules
```

## Getting Started

### 1. Start the Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
python main.py
```

(You can also run `uvicorn main:app --reload` or `uvicorn app.main:app --reload`.)

The API runs at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).
SQLite database `backend/placement_training.db` is created and seeded automatically on startup — no MySQL server required.

### 2. Start the Frontend (React + Vite)

In a separate terminal:

```bash
cd client
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests directly to the FastAPI backend.

### Production Build Check

```bash
cd client
npm run build
```

## Environment Variables (Optional)

- `DATABASE_URL` — override SQLite path with another SQLAlchemy URL (e.g., MySQL/PostgreSQL).
- `SECRET_KEY` — signing secret for bearer tokens (set in production).
- `CORS_ORIGINS` — comma-separated list of allowed frontend origins.
=======
# placement_assistant
The AI-Based Placement Training App is a smart web application developed to help college students prepare practically for campus placement opportunities.
>>>>>>> e840ddd14b435b3e1e81164edb1519b821523130
