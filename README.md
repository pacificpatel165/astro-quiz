# Astro Quiz 🔭

A simple, free-hosted flashcard/quiz web app for CBSE Class 11 & 12 students to learn **Astronomy concepts** linked to their existing Physics, Chemistry, and Maths knowledge (e.g., Trigonometry → measuring stellar distances).

---

## Status: Step 1 of 6 — Foundation Complete ✅

| Step | Feature | Status |
|---|---|---|
| 1 | Project scaffold, DB models, Auth (admin/student login), Admin creates students | ✅ Done |
| 2 | — | (merged into Step 1) |
| 3 | — | (merged into Step 1) |
| 4 | Seed real Astronomy/Trigonometry questions | 🔜 Next |
| 5 | Flashcard quiz engine (topic picker → MCQ → hint → explanation panel) | 🔜 Pending |
| 6 | Student progress dashboard | 🔜 Pending |
| 7 | Docker + Render + Neon deployment | 🔜 Pending |

---

## Tech Stack

| Layer | Choice |
|---|---|
| Backend | Flask (Python) |
| Database | SQLite (local dev) → PostgreSQL via Neon (production) |
| ORM | SQLAlchemy (Flask-SQLAlchemy) |
| Auth | Flask-Login (session-based), Werkzeug password hashing |
| Frontend | Jinja2 templates + Bootstrap 5 |
| Package manager | **uv** (not pip) |
| Hosting target | Render.com (free tier) |

> **Note on database setup:** Tables are created automatically on app startup via `db.create_all()` inside the app factory — there is no separate migration step to run. This is intentionally simple for early development. If a model changes later and you hit a schema mismatch, the fix is: delete `instance/astro_quiz.db` and restart the app to rebuild it fresh.


| Concern | Choice	| Cost |
|---------|---------|------|
| Hosting     | Render.com Web Service | Free |
| Container	  | Docker (optional but recommended)	| Free |
| Orchestration	| None (K8s not needed at this scale)	| — |
| Web server  | Gunicorn	| Free |
| Backend framework	| Flask	| Free |
| Database	| Neon Postgres	| Free tier |
| CI/CD	| GitHub → Render auto-deploy	| Free |
| Frontend	| Jinja2 + Bootstrap 5	| Free |


---

## Architecture Overview
┌─────────────────────────────────────────────────────────┐
│  CLIENT (Browser)                                       │
│  HTML/Jinja2 templates + Bootstrap 5 + minimal JS       │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTPS
┌───────────────────────▼───────────────────────────────────┐
│  RENDER.COM (Free Web Service)                            │
│  ┌───────────────────────────────────────────────────┐    │
│  │ Docker container                                  │    │
│  │  Gunicorn (WSGI server, 2-3 workers)              │    │
│  │   → Flask app (routes, auth, quiz logic)          │    │
│  └───────────────────────────────────────────────────┘    │
└───────────────────────┬───────────────────────────────────┘
                        │ SSL connection string
┌───────────────────────▼───────────────────────────────────┐
│  NEON.TECH (Free Postgres, separate host)                 │
│  Users | Subjects | Topics | Questions | Options |        │
│  QuizAttempts | AttemptAnswers                            │
└───────────────────────────────────────────────────────────┘

---

## Project Structure

```
astro-quiz/
├── app/
│   ├── __init__.py          # App factory: wires db, login, csrf, blueprints, auto-creates tables
│   ├── models.py             # All DB tables: User, Subject, Topic, Question, Option,
│   │                          # QuizAttempt, AttemptAnswer
│   ├── auth/                 # Login/logout (shared by admin & student)
│   │   ├── routes.py
│   │   └── forms.py
│   ├── admin/                 # Admin dashboard + create student accounts
│   │   ├── routes.py
│   │   └── forms.py
│   ├── quiz/                  # Topic picker + flashcard quiz engine (placeholder → Step 5)
│   │   └── routes.py
│   ├── progress/              # Student progress dashboard (placeholder → Step 6)
│   │   └── routes.py
│   ├── templates/
│   │   ├── base.html          # Shared layout, navbar, Bootstrap
│   │   ├── auth/login.html
│   │   ├── admin/dashboard.html
│   │   ├── admin/create_student.html
│   │   ├── quiz/choose_topic.html
│   │   └── progress/dashboard.html
│   └── static/                 # CSS/JS/images (currently empty, Bootstrap loaded via CDN)
├── seed_data/                  # Will hold Astronomy question JSON (Step 4)
├── config.py                   # Reads SECRET_KEY, DATABASE_URL from env; defaults to SQLite locally
├── run.py                       # Entry point: starts the Flask dev server
├── create_admin.py              # One-time interactive script to create the first admin account
├── pyproject.toml                # Dependency list, managed by uv
├── .env.example                  # Template for local secrets (copy to .env, which is git-ignored)
└── .gitignore
```

---

## How to read the code — where to start, where to end

Browser request
      │
      ▼
run.py                 ← START HERE. Entry point. Just calls create_app() and starts the server.
      │
      ▼
app/__init__.py         ← The "app factory". Wires everything together:
      │                    - creates the Flask app
      │                    - connects config.py (DB settings)
      │                    - registers db, login_manager, csrf
      │                    - registers the 4 blueprints (auth, admin, quiz, progress)
      │                    - defines the "/" route that redirects based on role
      ▼
app/models.py            ← The DB schema (User, Subject, Topic, Question, Option,
                             QuizAttempt, AttemptAnswer). Read this early — every
                             blueprint depends on these tables.
      │
      ▼
app/<blueprint>/routes.py  ← Where actual logic lives per feature area:
      │                        - app/auth/routes.py    → login/logout
      │                        - app/admin/routes.py   → dashboard, create student
      │                        - app/quiz/routes.py    → topic picker (placeholder for now)
      │                        - app/progress/routes.py→ progress page (placeholder for now)
      ▼
app/<blueprint>/forms.py   ← WTForms field definitions used by that blueprint's routes
      │
      ▼
app/templates/<blueprint>/*.html  ← END HERE. The HTML actually rendered to the browser,
                                    all extending templates/base.html for shared layout/nav

---

## Setup & Run (WSL / Linux)

### 1. Install `uv` (one-time, skip if already installed)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
uv --version   # confirm it's installed
```

### 2. Get the project and install dependencies
```bash
git clone https://github.com/pacificpatel165/astro-quiz
uv sync
```
This reads `pyproject.toml` and creates a `.venv/` automatically — no manual venv activation needed if you prefix commands with `uv run`.

### 3. Create your admin account
```bash
uv run python create_admin.py
```
You'll be prompted for name, email, and password. Tables are created automatically the first time this runs.

### 4. Start the server
```bash
uv run python run.py
```
Open **http://127.0.0.1:5000** in your browser and log in with the admin account you just created.

---

## What You Can Test Right Now

- **Admin login** → lands on Admin Dashboard
- **"+ Create Student"** button → creates a student account (email + password), which appears in the student list
- **Student login** (using the account you just created) → redirects to a placeholder "Choose Topic" page, confirming role-based routing works
- **Route protection** → logging out and visiting `/admin/dashboard` directly redirects you to `/login`

The quiz/flashcard functionality itself, hints, explanation panel, and progress tracking are placeholders right now — they're built in Steps 4–6.

---

## Common Commands Reference

| Task | Command |
|---|---|
| Install/update dependencies | `uv sync` |
| Add a new package | `uv add <package-name>` |
| Run the app | `uv run python run.py` |
| Create another admin | `uv run python create_admin.py` |
| Stop the server | `Ctrl + C` |
| Reset the database (dev only) | `rm instance/astro_quiz.db` then restart the app |

---

## Notes on Working in WSL

- Keep the project inside the **Linux filesystem** (e.g. `~/MyWorkSpace/...`), not under `/mnt/c/...`. Windows-mounted folders are slower for Python/git operations and can leave stray `*:Zone.Identifier` metadata files (harmless Windows "downloaded from internet" markers) scattered through the project. These are already excluded in `.gitignore`, but avoiding `/mnt/c` prevents them entirely.

---

## Environment Variables

Copy `.env.example` to `.env` for local development:
```bash
cp .env.example .env
```
- `SECRET_KEY` — used for session signing; set to any random string locally
- `DATABASE_URL` — leave unset locally (SQLite is used automatically). Set to your Neon Postgres connection string only when deploying to Render.

---

## Roadmap (What's Coming Next)

1. **Step 4:** `seed_data/astronomy_questions.json` with real Astronomy questions linked to Trigonometry/Physics/Chemistry concepts, plus a script to load them into the DB
2. **Step 5:** Full flashcard quiz engine — topic selection, 15–20 random questions per session, MCQ submission, hint reveal, detailed explanation panel after each answer
3. **Step 6:** Progress dashboard — per-topic accuracy, weak-area identification, attempt history over time
4. **Step 7:** `Dockerfile`, Render deployment config, and Neon Postgres connection for production
