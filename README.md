# Astro Quiz 🔭

A free-hosted learning platform for CBSE Class 11 & 12 students, teaching Astronomy by connecting it directly to the Mathematics, Physics, and Chemistry they're already studying — plus a periodically-refreshed "what's happening in space right now" section.

---

## 1. What's built

| Area | Status |
|---|---|
| Admin/student auth, admin creates students | ✅ |
| 28 fully-authored topics across 4 subjects (see catalog below) | ✅ |
| Rich "Learning Journey" per topic (motivation, concept walkthrough, curiosity, flashcards, diagram, real image, real mission, references, reasoning challenge) | ✅ |
| MCQ quiz engine (shuffled options, hints, explanations) | ✅ |
| Student progress dashboard + admin view of any student | ✅ |
| Two-way-ish feedback: students flag specific questions or general topic issues; admin sees a merged inbox | ✅ |
| Docker + Render + Neon deployment, with a safe way to push new content without wiping production | ✅ |

---

## 2. Architecture — hosting to browser

```
┌──────────────────────────────────────────────────────────┐
│  BROWSER (student/admin)                                 │
│  Server-rendered HTML (Jinja2 + Bootstrap 5), no JS      │
│  framework - every page is a full page load              │
└───────────────────────┬──────────────────────────────────┘
                        │ HTTPS
┌───────────────────────▼────────────────────────────────────┐
│  RENDER.COM (free Web Service)                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │ Docker container (see Dockerfile)                  │    │
│  │   Gunicorn (1 worker - see section 10 on why)      │    │
│  │     → Flask app (app/__init__.py: create_app())    │    │
│  │        - runs db.create_all() on every startup     │    │
│  │        - runs bootstrap.py (auto admin + auto seed │    │
│  │          + new-topic loading), env-var controlled  │    │
│  └────────────────────────────────────────────────────┘    │
└───────────────────────┬────────────────────────────────────┘
                        │ SQL over TLS (psycopg2)
┌───────────────────────▼────────────────────────────────────┐
│  NEON.TECH (free, persistent PostgreSQL - separate host)   │
│  users | subjects | topics | flashcards | questions |      │
│  options | quiz_attempts | attempt_answers |               │
│  question_feedback | topic_feedback                        │
└────────────────────────────────────────────────────────────┘
```

**Why this shape** (recap of decisions made early and never revisited): server-rendered Flask over a React+API split, since the project's priority was content quality, not frontend architecture. Docker for portability, not orchestration — one container, no Kubernetes. Database as a separate always-on service (Neon), since Render's free tier doesn't guarantee persistent local disk.

---

## 3. The "Learning Journey" — student-facing design flow

```
/quiz/topics                    Choose a Subject (dropdown) -> Choose a Topic (dropdown)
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
        ├──► /quiz/revise/<topic_id>          📚 Optional flashcard deck (colorful flip cards, ungraded)
        │
        ├──► /quiz/topic/<topic_id>/feedback  💬 General feedback about this topic (dedicated page)
        │
        ▼
/quiz/start/<topic_id>          Creates a QuizAttempt, picks up to 20 random questions
        │
        ▼
/quiz/attempt/<id>/question/<n> 📝 One MCQ at a time - shuffled options, optional hint,
                                💬 "Ask a Question" about this specific question (inline)
                                 then correct/incorrect + explanation + diagram/image if present
        │
        ▼
/quiz/attempt/<id>/results      Final score, accuracy %, retry or pick another topic
```

**Admin-facing flow:**
```
/login → /admin/dashboard → "+ Create Student"
                           → "View Progress" per student (reuses the student's own dashboard logic)
                           → "💬 Student Feedback" (badge shows unresolved count)
                                → merged inbox: per-question + general feedback, newest first,
                                  "Mark Resolved" moves an item out of the unresolved list
```

---

## 4. Code flow — where to start reading

```
run.py                    START HERE. Calls create_app(), starts Gunicorn/Flask dev server.
   │
   ▼
app/__init__.py           App factory. Wires db/login/csrf, registers 4 blueprints, runs
   │                      db.create_all(), then bootstrap.py's startup sequence (section 10).
   ▼
app/models.py             The DB schema (section 5). Read early - everything depends on it.
   ▼
app/bootstrap.py          Shared logic: auto-admin creation, auto-seeding, base-subject
   │                      creation, and the SEED_NEW_FILES mechanism for pushing new
   │                      content to production without wiping anything.
   ▼
app/<blueprint>/routes.py Per-feature request handling:
   │                        - auth/routes.py      → login/logout
   │                        - admin/routes.py     → dashboard, create student, student
   │                                                  progress, feedback inbox
   │                        - quiz/routes.py      → topic_intro, revise, start_quiz,
   │                                                  show_question, results,
   │                                                  submit_question_feedback,
   │                                                  topic_feedback_form
   │                        - progress/routes.py  → student's own progress (thin wrapper
   │                                                  around progress/service.py)
   ▼
app/templates/**/*.html   END HERE. All extend templates/base.html.
```

---

## 5. Data model (entity relationships)

```
User (admin or student)
  ├─< QuizAttempt ─< AttemptAnswer ──> Question, Option
  ├─< QuestionFeedback ──> Question    (feedback about one specific MCQ)
  └─< TopicFeedback ──> Topic          (general feedback about a whole topic)

Subject (Mathematics / Physics / Chemistry / Astronomy)
  └─< Topic
        │     Rich content: motivation_text, curiosity_questions_json,
        │     concept_explanation_json, topic_diagram_svg, gallery_images_json,
        │     references_json, space_mission_*, challenge_question_*
        │
        ├─< FlashCard        (front/back revision cards, ungraded)
        │
        └─< Question
              │     Per-question extras: hint_text, explanation_text, diagram_svg,
              │     image_url/caption/credit, is_challenge
              │
              └─< Option       (4 per question, exactly 1 is_correct)
```

`*_json` fields are `TEXT` columns holding serialized JSON lists, parsed via helper methods on `Topic` (`get_curiosity_questions()`, `get_references()`, etc.) — avoids extra join tables for content that's always read as a whole list.

`QuestionFeedback` and `TopicFeedback` are deliberately separate, simple tables — one-directional (student → admin), no threading. The admin inbox route merges both into one normalized, sorted list for display (see `admin/routes.py`'s `feedback_inbox()`).

---

## 6. The full topic catalog (28 topics)

| Subject | Topics |
|---|---|
| **Mathematics** (5) | Trigonometry & Stellar Distances · Conic Sections & Planetary Orbits · Vectors & Navigating in 3D Space · Calculus & the Expanding Universe · Differential Equations & Orbital Mechanics |
| **Physics** (10) | Gravitation & Orbital Mechanics · Thermal Radiation & Classifying Stars · Rotational Motion & Angular Momentum in Space · Waves, Doppler Effect & the Expanding Universe · Units & Measurements · Optics & How Telescopes Work · Rocket Propulsion & Newton's Third Law · Nuclear Physics & How Stars Shine · Variable Stars & Pulsars · Earth's Magnetic Field & Auroras |
| **Chemistry** (6) | Atomic Structure & Reading a Star's Spectrum · The Periodic Table Written in the Stars · Chemical Bonding & Interstellar Molecules · Solutions: Oceans on Icy Moons · Electrochemistry: Batteries for Mars Rovers · Biomolecules & Origins of Life in Space |
| **Astronomy** (7) | The Solar System · Life Cycle of Stars · Black Holes & Exotic Objects · Exoplanets & the Search for Life · The Big Bang & Cosmology · History of Space Exploration · **Astronomy Current Affairs** (see section 7) |

Every topic (except Current Affairs) is evergreen — tied to a fixed syllabus concept, never expected to go stale. Content-authoring approach for every one of them: research real NASA/ESA sources first, verify every image URL actually resolves before using it, verify every real-world fact (missions, dates, records) via search rather than training-data memory, then write 15 MCQs + full rich content, then run an automated integrity check (every topic has exactly 5 flashcards, 5 curiosity questions, 4 concept steps, and every question has exactly 4 options with exactly 1 correct) before ever shipping it.

---

## 7. The one topic that's different on purpose: Astronomy Current Affairs

Unlike the other 27 topics, this one covers live, moving events (e.g. a specific space mission launch, a telescope's first light, an upcoming eclipse) and is refreshed periodically rather than being permanent. Design decisions specific to this topic:

- **The topic name never changes** (`"Astronomy Current Affairs"`, no date in the name) — a quarterly refresh just replaces its content via the normal seeding pipeline, it doesn't create a new topic each time.
- **Honesty over false permanence.** Its `description` field states plainly when it was last updated, and the content itself teaches *why* that matters and how to verify currency — the lesson isn't just the space news, it's modeling how to treat time-sensitive information.
- **Refreshing it is real work, not a toggle.** Each refresh means redoing the same research-and-verify process as building a new topic — check current NASA news, verify facts and image URLs are still live, don't rely on memory.

---

## 8. The feedback system

Two independent, simple, one-directional (student → admin) channels:

- **Per-question feedback** (`QuestionFeedback`) — an "💬 Ask a Question" button inline on each MCQ, for issues specific to that exact question. Submission is deliberately independent of quiz session state (only needs the question ID), so it can never break due to an expired session.
- **General topic feedback** (`TopicFeedback`) — a `💬 Feedback` button on the topic intro page, linking to a **dedicated page** (not an inline collapsible section — that was tried first and discarded because the collapsed form could open below the fold with no scroll-into-view, making it easy to miss).

Admin sees both merged into one inbox (`/admin/feedback`), newest-first, each tagged "Specific question" or "General feedback", with an unresolved-count badge on the dashboard. No threading, no reply-to-student capability, no real-time notification (admin just checks the page) — deliberately scoped this way; see section 10's note on why two-way messaging is a materially bigger feature than this.

---

## 9. Project Structure

```
astro-quiz/
├── app/
│   ├── __init__.py            App factory
│   ├── models.py              All DB tables (section 5)
│   ├── bootstrap.py           Admin creation, seeding, SEED_NEW_FILES mechanism
│   ├── auth/                  Login/logout
│   ├── admin/                 Dashboard, create student, student progress, feedback inbox
│   ├── quiz/                  Topic intro, revision, MCQ engine, both feedback flows
│   ├── progress/              Student's own progress dashboard
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/, admin/ (incl. feedback.html), progress/
│   │   └── quiz/
│   │       ├── choose_topic.html      Subject dropdown -> Topic dropdown
│   │       ├── topic_intro.html       The Learning Journey page
│   │       ├── topic_feedback.html    Dedicated general-feedback page
│   │       ├── revise.html            Colorful flip-card flashcard deck
│   │       ├── flashcard.html         MCQ, one question at a time, incl. per-question feedback
│   │       └── results.html
│   └── static/                    (empty - Bootstrap loaded via CDN)
├── seed_data/
│   ├── astronomy_<subject>_<topic>.json   One file per school-subject-connected topic
│   ├── astronomy_<theme>.json             One file per general-astronomy topic
│   └── load_seed_data.py                  LOCAL DEV ONLY - force-reloads all seed JSON
├── config.py, run.py, create_admin.py, create_admin_from_env.py
├── Dockerfile, .dockerignore, render.yaml, DEPLOYMENT.md
└── pyproject.toml / uv.lock               Dependencies, managed by uv
```

**Seed file naming convention:** `astronomy_<subject>_<topic>.json` for topics tied to a specific school subject/chapter (e.g. `astronomy_physics_optics.json`), or `astronomy_<theme>.json` for general astronomy knowledge (e.g. `astronomy_black_holes.json`).

---

## 10. Infrastructure relationships & the bootstrap sequence

On every single startup, in order:
1. `db.create_all()` — creates any tables that don't exist yet. **Only adds tables/columns, never alters existing ones.**
2. `create_admin_if_configured()` — creates an admin only if `ADMIN_NAME`/`ADMIN_EMAIL`/`ADMIN_PASSWORD` are set and that email doesn't already exist.
3. `seed_questions_if_empty()` — loads every file in `SEED_FILES`, but **only if the `subjects` table is currently empty** (gated by `AUTO_SEED=true`). This is a one-time bootstrap, not a sync mechanism.
4. `ensure_base_subjects()` — always runs; only adds missing Subject rows (Mathematics/Physics/Chemistry/Astronomy), so the dropdown always shows all 4 even before every subject has topics.
5. `seed_new_topics_from_env()` — only runs if `SEED_NEW_FILES` is set. This is **how new topics get added to a live production DB** without shell access and without wiping anything: set it to a comma-separated file list (or the literal string `all` to reload everything), redeploy once, then remove the env var. Safe to re-run on any file, new or already-loaded — it matches by name and replaces, never duplicates, and never touches the `users` table.

**Why Gunicorn runs 1 worker, not more:** running 2 workers on the free tier's single-CPU allocation created a real, reproduced race condition — both workers independently checking "is the DB empty?" before either had committed, causing a `UniqueViolation` crash on `Subject.name`. Reduced to `${WEB_CONCURRENCY:-1}` (Render's own recommended value), and `seed_questions_if_empty()` also catches `IntegrityError` as defense-in-depth in case this ever runs multi-worker again.

**New tables are simple; new columns on existing tables are not.** Adding `QuestionFeedback`/`TopicFeedback` needed zero manual SQL — `db.create_all()` handles brand-new tables automatically, confirmed by testing against a populated DB before shipping it. Adding a *column* to an existing table (as happened several times with `Topic`/`Question` during content buildout) is the case that needs manual `ALTER TABLE` statements in Neon's SQL Editor, since `db.create_all()` won't touch existing tables.

---

## 10.1 The Additive-Only Schema Policy - never wipe production again

Every future change to this project must fall into one of these three categories, in strict order of preference:

1. **New data via `SEED_NEW_FILES`** - adding or updating a topic. Zero schema risk, already fully automated (section 10, step 5).
2. **New Subject/tier entries via `BASE_SUBJECTS`** - adding a new subject grouping (e.g. a future `"Astronomy + Biology"`, or `"Mathematics + Chemistry"`). Zero schema risk, already automated via `ensure_base_subjects()` (section 10, step 4).
3. **A new COLUMN on an existing table** - the only category that ever needs a manual step: one `ALTER TABLE ... ADD COLUMN IF NOT EXISTS ...` in Neon's SQL Editor, run once, before deploying the code that reads/writes it. Never a `DROP TABLE`, never a full wipe.

**Explicitly banned going forward, no exceptions:**
- Deleting a table or column that already holds real student data.
- Renaming or repurposing an existing table/column to mean something different (rename the *data*, i.e. a Subject's `name` value, freely - never the schema itself, without following the pattern above).
- Any change whose instructions amount to "delete the production database and start over."

**If a genuinely new requirement can't be satisfied by 1-3 above** (an actual structural relationship change, not just an addition) - that is the one legitimate trigger for adopting a real migration tool (Alembic). Even then, real migrations are designed to be additive and reversible, never "wipe and restart."

This policy is exactly why every reorganization so far - the original single-Astronomy-subject split, the Astronomy + Maths/Physics/Chemistry regrouping, the entire feedback system, tier tagging, and per-question type tagging - was possible without ever touching a real student's account, quiz history, or feedback.

---

## 11. Local development setup

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # one-time: install uv
uv sync                                           # install dependencies
uv run python create_admin.py                     # creates DB tables + your admin account
uv run python seed_data/load_seed_data.py         # loads all 28 topics + rich content
uv run python run.py                              # dev server at http://127.0.0.1:5000
```

Re-running `load_seed_data.py` after editing a seed JSON force-replaces that topic's questions/flashcards/content — it never touches student accounts, quiz history, or feedback.

---

## 12. Deployment (Neon + Render + Docker)

Full walkthrough in `DEPLOYMENT.md`. Summary: Neon Postgres project → push to GitHub → Render "New + Blueprint" (uses `render.yaml`) → set `DATABASE_URL`, `ADMIN_NAME`/`ADMIN_EMAIL`/`ADMIN_PASSWORD`, `AUTO_SEED=true` → deploy. No Shell access needed anywhere in this process (Render's free tier doesn't have one) — everything bootstraps itself from environment variables (section 10).

**Adding a new topic to production later:** push the new seed JSON + updated `bootstrap.py`, set `SEED_NEW_FILES=all` (or the specific filename), redeploy, confirm the logs, remove the env var.

---

## 13. Known limitations / design decisions (read before changing the schema)

- **No migration tool.** `db.create_all()` only adds new tables/columns, never alters existing ones. New tables (like the feedback tables) are free; changing an existing column's type or adding a column to an existing table needs manual `ALTER TABLE` in Neon's SQL Editor. Worth reconsidering (real migrations, e.g. Alembic) once there's real, valuable production data to protect.
- **Quiz question order is stored in the Flask session, not the database.** If a session expires mid-quiz, the student restarts that topic; completed attempts and progress history are unaffected.
- **Server-rendered HTML, not a React SPA — a deliberate choice**, made explicitly to prioritize content quality over frontend architecture for a project this size. Nothing here blocks building a React frontend later on top of a stable backend.
- **Options are shuffled server-side on every render**, specifically so a student can't game the quiz by memorizing option position.
- **Feedback is one-directional with no reply capability.** A student can flag an issue; admin can only mark it resolved, not respond. Two-way messaging was scoped and deliberately deferred — it's a materially different kind of feature (write-heavy, user-generated, permanent data with no seed-file source of truth, real-time delivery questions, and a new class of authorization requirements this app hasn't needed before).
- **Astronomy Current Affairs will go stale without active maintenance.** This is accepted as a reasonable tradeoff *because* the topic is explicit about its own freshness — see section 7.

---

## 14. Common commands reference

| Task | Command |
|---|---|
| Install/update dependencies | `uv sync` |
| Run the app | `uv run python run.py` |
| Create another admin | `uv run python create_admin.py` |
| Reload/update all content | `uv run python seed_data/load_seed_data.py` |
| Reset local DB from scratch | `rm instance/astro_quiz.db` then restart the app |
| Build the Docker image locally | `docker build -t astro-quiz .` |

---

## 15. Project status

All originally-scoped content (Strong + Medium queues, 28 topics total) is complete, verified, and tested. The feedback system gives students a way to flag issues without needing a bigger messaging feature. Remaining open items, in rough priority order if this project resumes:

1. Real DB migrations, once there's production data worth protecting beyond what a reseed can restore
2. Two-way admin-student messaging (see section 13 for why it's a bigger lift than it looks)
3. Ongoing quarterly refresh of Astronomy Current Affairs
4. Whatever new topics come up beyond the original 28