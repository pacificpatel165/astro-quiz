# Astro Quiz 🔭

A free-hosted flashcard/quiz web app for CBSE Class 11 & 12 students to learn **Astronomy concepts** by connecting them to Maths and Physics they already know — e.g. Trigonometry → measuring stellar distances, Gravitation → satellite orbits.

---

## 1. What's built so far

| Area | Status |
|---|---|
| Admin/student auth, admin creates students | ✅ |
| Astronomy question bank (2 topics, 30 MCQs total) | ✅ |
| Flashcard-style MCQ quiz engine (shuffled options, hints, explanations) | ✅ |
| Student progress dashboard (per-topic accuracy, weak-topic flagging) + admin view of any student | ✅ |
| Docker + Render + Neon deployment | ✅ |
| Rich "Learning Journey" per topic (motivation, concept walkthrough, curiosity, revision flashcards, diagrams, real images, real missions, references, reasoning challenge) | ✅ (2 topics fully built as templates) |

---

## 2. Architecture — hosting to browser

```
┌──────────────────────────────────────────────────────────┐
│  BROWSER (student/admin)                                 │
│  Server-rendered HTML (Jinja2 + Bootstrap 5), no JS       │
│  framework - every page is a full page load               │
└───────────────────────┬────────────────────────────────────┘
                         │ HTTPS
┌───────────────────────▼────────────────────────────────────┐
│  RENDER.COM (free Web Service)                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ Docker container (see Dockerfile)                    │    │
│  │   Gunicorn (2 workers, binds to $PORT)                │    │
│  │     → Flask app (app/__init__.py: create_app())       │    │
│  │        - runs db.create_all() on every startup        │    │
│  │        - runs bootstrap.py (auto admin + auto seed)   │    │
│  │        controlled by env vars, on every startup       │    │
│  └────────────────────────────────────────────────────┘    │
└───────────────────────┬────────────────────────────────────┘
                         │ SQL over TLS (psycopg2)
┌───────────────────────▼────────────────────────────────────┐
│  NEON.TECH (free, persistent PostgreSQL - separate host)    │
│  users | subjects | topics | flashcards | questions |       │
│  options | quiz_attempts | attempt_answers                   │
└────────────────────────────────────────────────────────────┘
```

**Why this shape:**
- **No separate frontend/API split.** Flask renders HTML directly (Jinja2 templates). We deliberately chose this over a React+API split — see the "Design decisions" section below for why.
- **Docker exists for portability, not orchestration.** One container, no Kubernetes — a small class-project app doesn't need it. See `Dockerfile`.
- **Database is a separate always-on service (Neon), not bundled with the web app.** Render's free tier doesn't guarantee persistent local disk across deploys, so SQLite (used locally) is swapped for Postgres in production via the `DATABASE_URL` env var — same codebase, different connection string (see `config.py`).

---

## 3. The "Learning Journey" — student-facing design flow

This is the actual page-by-page flow a student experiences, and it's the best mental model for the whole app:

```
/quiz/topics                    Choose a subject/topic
        │
        ▼
/quiz/intro/<topic_id>          🌟 Motivation
                                 📖 Concept walkthrough (topic-level narrative)
                                 🤔 Curiosity questions
                                 📊 Topic diagram
                                 🖼 Real-world image gallery
                                 🚀 Real space mission + fun fact
                                 📚 References (NCERT + external)
                                 🎯 Challenge question (reasoning, "think first, then reveal")
        │
        ├──────────────► /quiz/revise/<topic_id>   📚 Optional flashcard deck (front/back, ungraded)
        │
        ▼
/quiz/start/<topic_id>          Creates a QuizAttempt, picks 15-20 random questions
        │
        ▼
/quiz/attempt/<id>/question/<n> 📝 One MCQ at a time - shuffled options, optional hint,
                                 then correct/incorrect + explanation panel + diagram/image
                                 if that specific question has one, then "Next"
        │
        ▼
/quiz/attempt/<id>/results      Final score, accuracy %, retry or pick another topic
```

The **admin-facing flow** is much simpler:
```
/login → /admin/dashboard → "+ Create Student" (admin.create_student)
                           → "View Progress" per student (admin.student_progress,
                              reuses the exact same dashboard template/logic as
                              the student's own /progress/ page)
```

---

## 4. Code flow — where to start reading, and where it ends

Think in three layers; a request always flows top → down:

```
run.py                    START HERE. Just calls create_app() and starts Gunicorn/Flask dev server.
   │
   ▼
app/__init__.py           The "app factory". Wires db, login_manager, csrf, registers all
   │                      4 blueprints, runs db.create_all(), then runs app/bootstrap.py's
   │                      auto-admin/auto-seed logic (env-var controlled, idempotent).
   ▼
app/models.py             The DB schema. Read this early - every blueprint depends on it.
   │                      (See section 5 for the full entity relationship picture.)
   ▼
app/bootstrap.py          Shared logic used by BOTH production auto-start AND local dev
   │                      scripts: creates an admin from env vars if configured, and loads
   │                      seed_data/*.json into the DB (used by seed_data/load_seed_data.py
   │                      for local dev, and automatically on first prod startup).
   ▼
app/<blueprint>/routes.py Where actual request-handling logic lives, per feature area:
   │                        - app/auth/routes.py     → login/logout
   │                        - app/admin/routes.py    → dashboard, create student, view any
   │                                                     student's progress
   │                        - app/quiz/routes.py     → topic_intro, revise, start_quiz,
   │                                                     show_question, results
   │                        - app/progress/routes.py → student's own progress dashboard
   │                                                     (thin wrapper around progress/service.py)
   ▼
app/progress/service.py   Shared calculation logic (accuracy %, weak-topic flagging, attempt
   │                      history) - written once, used by both the student's own view and
   │                      the admin's view of any student, so the numbers can never diverge.
   ▼
app/<blueprint>/forms.py  WTForms field definitions (login, create-student forms only -
   │                      the quiz MCQ form is plain HTML, not a WTForms object)
   ▼
app/templates/**/*.html   END HERE. Actual HTML rendered to the browser. All extend
                           templates/base.html for shared nav/layout.
```

**Practical way to trace any one feature** (e.g. "how does the quiz score get calculated?"):
1. `app/templates/quiz/flashcard.html` — the MCQ form the browser shows
2. `app/quiz/routes.py`'s `show_question()` — validates the POST, looks up the selected `Option`, checks `.is_correct`, creates an `AttemptAnswer`, increments `attempt.score`
3. `app/models.py`'s `QuizAttempt.accuracy_pct` — the property that turns raw score into a percentage, used everywhere (results page, progress dashboard)

---

## 5. Data model (entity relationships)

```
User (admin or student)
  └─< QuizAttempt (one student, many attempts)
        └─< AttemptAnswer (one attempt, many answers - one per question)
               ├──> Question   (which question was answered)
               └──> Option     (which option was selected)

Subject ("Astronomy")
  └─< Topic ("Trigonometry & Stellar Distances", "Gravitation & Orbital Mechanics")
        │     Rich content lives here: motivation_text, curiosity_questions_json,
        │     concept_explanation_json, topic_diagram_svg, gallery_images_json,
        │     references_json, space_mission_*, challenge_question_*
        │
        ├─< FlashCard        (front/back revision cards, ungraded)
        │
        └─< Question          (the graded MCQ bank)
              │     Per-question extras: hint_text, explanation_text, diagram_svg,
              │     image_url/caption/credit, is_challenge
              │
              └─< Option       (4 per question, exactly 1 is_correct)
```

JSON-list-shaped fields (`curiosity_questions_json`, `concept_explanation_json`,
`gallery_images_json`, `references_json`) are stored as `TEXT` columns containing
serialized JSON, with helper methods on the `Topic` model
(`get_curiosity_questions()`, `get_references()`, etc.) that parse them safely.
This avoids extra join tables for content that's always read as a whole list,
never queried individually.

---

## 6. Project Structure

```
astro-quiz/
├── app/
│   ├── __init__.py            App factory - wires everything together
│   ├── models.py               All DB tables (see section 5)
│   ├── bootstrap.py             Shared admin-creation + seeding logic
│   ├── auth/                    Login/logout
│   │   ├── routes.py
│   │   └── forms.py
│   ├── admin/                    Admin dashboard, create student, view student progress
│   │   ├── routes.py
│   │   └── forms.py
│   ├── quiz/                     Topic intro, revision deck, MCQ quiz engine, results
│   │   └── routes.py
│   ├── progress/                  Student's own progress dashboard
│   │   ├── routes.py
│   │   └── service.py              Shared calculation logic (used by admin view too)
│   ├── templates/
│   │   ├── base.html                Shared layout, navbar, Bootstrap
│   │   ├── auth/login.html
│   │   ├── admin/dashboard.html, create_student.html
│   │   ├── progress/dashboard.html   (used for both student's own view AND admin's view)
│   │   └── quiz/
│   │       ├── choose_topic.html      Subject/topic list
│   │       ├── topic_intro.html        The "Learning Journey" page (section 3)
│   │       ├── revise.html              Front/back flashcard deck
│   │       ├── flashcard.html           The graded MCQ, one question at a time
│   │       └── results.html             Final score page
│   └── static/                    (currently empty - Bootstrap loaded via CDN)
├── seed_data/
│   ├── astronomy_trigonometry.json  Topic 1: 15 MCQs + full rich content
│   ├── astronomy_gravitation.json   Topic 2: 15 MCQs + full rich content
│   └── load_seed_data.py             LOCAL DEV ONLY - force-reloads seed JSON into DB.
│                                      (Production seeding happens automatically via
│                                      bootstrap.py + AUTO_SEED=true, see section 8.)
├── config.py                      Reads SECRET_KEY, DATABASE_URL from env;
│                                    defaults to local SQLite if DATABASE_URL unset
├── run.py                          Entry point (dev server / what Gunicorn imports)
├── create_admin.py                  Interactive local admin creation
├── create_admin_from_env.py          Non-interactive admin creation (env vars)
├── Dockerfile                        Production container definition
├── .dockerignore
├── render.yaml                       Render Blueprint (one-click deploy config)
├── DEPLOYMENT.md                      Full Neon + Render deployment walkthrough
├── pyproject.toml / uv.lock           Dependencies, managed by uv (not pip)
└── .env.example                       Template for local secrets
```

---

## 7. Infrastructure relationships — how the pieces talk to each other

| Piece | Talks to | How | Why this shape |
|---|---|---|---|
| Browser | Render web service | HTTPS, session cookie for auth | No separate API - server renders full HTML pages |
| Render (Gunicorn/Flask) | Neon Postgres | `DATABASE_URL` env var, `psycopg2` driver over TLS | Free web hosting doesn't guarantee persistent local disk; DB needs to live somewhere durable and separate |
| Render (Gunicorn/Flask) | itself, on startup | `db.create_all()` + `app/bootstrap.py`, gated by env vars (`ADMIN_*`, `AUTO_SEED`) | Render's free tier has **no Shell access** - the app must be able to set itself up from environment variables alone, safely, every single restart (idempotent - never duplicates or wipes data after the first run) |
| Docker image | PyPI (build time only) | `uv sync --frozen` reads `pyproject.toml`/`uv.lock` | Reproducible, cached builds - only rebuilds the dependency layer when those files actually change |
| `render.yaml` | Render's dashboard | Read once at "New + Blueprint" time | Infrastructure-as-code - avoids manually clicking through service setup |

**On startup, every single time**, in order:
1. Gunicorn starts, imports `run:app` → calls `create_app()`
2. `db.create_all()` — creates any tables that don't exist yet (never alters existing ones - see the "Known limitation" below)
3. `create_admin_if_configured()` — creates an admin **only if** `ADMIN_NAME`/`ADMIN_EMAIL`/`ADMIN_PASSWORD` are set **and** that email doesn't already exist
4. `seed_questions_if_empty()` — loads `seed_data/*.json` **only if** `AUTO_SEED=true` **and** the `subjects` table is currently empty

Steps 3 and 4 are safe to leave configured permanently in Render - they're no-ops after the first successful run.

---

## 8. Local development setup (WSL)

```bash
# One-time: install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies (creates .venv/ automatically)
uv sync

# Create your admin account (creates DB tables automatically too - no separate step)
uv run python create_admin.py

# Load the Astronomy question bank + all rich content
uv run python seed_data/load_seed_data.py

# Run the dev server
uv run python run.py
```
Then open **http://127.0.0.1:5000**.

### Re-loading content after editing a seed JSON
`load_seed_data.py` always force-replaces that topic's questions/flashcards/content,
so the normal workflow while writing questions is: edit the JSON → re-run the script.
It does **not** touch student accounts or their quiz history.

---

## 9. Deployment (Neon + Render + Docker)

Full step-by-step walkthrough is in **`DEPLOYMENT.md`**. Summary:
1. Create a free Neon Postgres project, copy its connection string
2. Push this repo to GitHub
3. Render → New + Blueprint → connect the repo (uses `render.yaml`) → paste in `DATABASE_URL`, set `ADMIN_NAME`/`ADMIN_EMAIL`/`ADMIN_PASSWORD`/`AUTO_SEED=true`
4. Render builds the `Dockerfile`, deploys, and the app bootstraps itself (section 7) - no Shell access needed anywhere in this process

---

## 10. Known limitations / design decisions (read before changing the schema)

- **No migration tool (no Flask-Migrate/Alembic).** We deliberately removed this early on to keep local dev simple. `db.create_all()` only **adds new tables** — it will **not** alter an existing table if you add/remove a column in `models.py`.
  - **Local fix:** delete `instance/astro_quiz.db`, restart the app.
  - **Production fix:** run the equivalent `ALTER TABLE ...` statements manually in Neon's SQL Editor (each schema change so far has shipped with the exact SQL needed - check chat history / commit messages for the specific statements), then trigger a reseed if content also changed.
  - This is a conscious trade-off for a young project with no real student data at stake yet. Worth revisiting (either real migrations, or a safer in-app "reseed" admin tool) before this has real production usage.
- **Question order per quiz attempt is stored in the Flask session**, not the database. If a student's session expires mid-quiz, they're asked to restart that topic - their completed attempts and progress history are unaffected.
- **Server-rendered HTML (Flask + Jinja2), not a React SPA - by deliberate choice.** We evaluated a full React + JSON-API rewrite and chose to stay server-rendered, since the project's priority is content quality for students, not frontend architecture. This keeps deployment to a single Docker service with no CORS/token-auth complexity. Nothing here blocks building a React frontend later as a v2 on top of a stable backend.
- **Options are shuffled server-side on every question render** (not stored in a fixed order), specifically to prevent a student from gaming the quiz by memorizing option position rather than the actual answer.

---

## 11. Common commands reference

| Task | Command |
|---|---|
| Install/update dependencies | `uv sync` |
| Add a new package | `uv add <package-name>` |
| Run the app | `uv run python run.py` |
| Create another admin (interactive) | `uv run python create_admin.py` |
| Reload/update question content | `uv run python seed_data/load_seed_data.py` |
| Reset local DB from scratch | `rm instance/astro_quiz.db` then restart the app |
| Build the Docker image locally | `docker build -t astro-quiz .` |

---

## 12. Roadmap / open items

- Extend the same "Learning Journey" content structure to future topics beyond the current 2
- Build a proper in-app "reseed" tool for admins (avoids the manual SQL workaround above)
- Revisit real DB migrations once there's real student data worth protecting
- Everything else currently lives as open discussion in project chat history, not yet written down here