# Deployment Guide — Neon (Database) + Render (Hosting)

This deploys Astro Quiz for free using:
- **Neon.tech** — free, persistent PostgreSQL database
- **Render.com** — free web hosting, builds your `Dockerfile` automatically

---

## Part 1 — Create your free Postgres database (Neon)

1. Go to **https://neon.tech** and sign up (GitHub login is fastest).
2. Click **Create a project**. Name it `astro-quiz` (or anything).
3. Once created, go to the project's **Dashboard** → **Connection Details**.
4. Copy the **connection string**. It looks like:
   ```
   postgresql://neondb_owner:AbC123xyz@ep-cool-name-12345.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```
5. Save this somewhere safe — you'll paste it into Render in Part 2 as `DATABASE_URL`.

> Neon's free tier includes a persistent database (unlike some other free-tier Postgres options that auto-expire), so this is a one-time setup.

---

## Part 2 — Push your code to GitHub

Render deploys by connecting to a GitHub repo.

```bash
cd astro-quiz
git init
git add .
git commit -m "feat: MVP - auth, astronomy quiz engine, and progress dashboard"
```

Create a new empty repo on GitHub (no README/license, so it stays empty), then:
```bash
git remote add origin https://github.com/<your-username>/astro-quiz.git
git branch -M main
git push -u origin main
```

---

## Part 3 — Deploy to Render

### Option A: Blueprint (uses the included `render.yaml`, recommended — fewer manual steps)

1. Go to **https://render.com**, sign up / log in (GitHub login is fastest).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub account if prompted, then select your `astro-quiz` repo.
4. Render will detect `render.yaml` and show the `astro-quiz` web service it's about to create.
5. Before clicking Apply, you'll be prompted for the `DATABASE_URL` env var (marked `sync: false` in the blueprint) — paste your **Neon connection string** here.
6. Click **Apply**. Render will build your `Dockerfile` and deploy.

### Option B: Manual Web Service (if you skip render.yaml)

1. **New +** → **Web Service** → connect your `astro-quiz` repo.
2. Runtime: select **Docker** (Render auto-detects the `Dockerfile`).
3. Plan: **Free**.
4. Under **Environment Variables**, add:
   - `SECRET_KEY` → any long random string (or click "Generate")
   - `DATABASE_URL` → your Neon connection string from Part 1
5. Click **Create Web Service**.

---

## Part 4 — First deploy: automatic setup (no Shell access needed)

Render's **free tier does not include Shell/terminal access** — that's a paid feature. Instead, this app bootstraps itself automatically on startup, controlled entirely by environment variables, so you never need a shell.

1. In your Render service → **Environment**, add these variables (in addition to `SECRET_KEY` and `DATABASE_URL` from Part 3):

   | Key | Value |
   |---|---|
   | `ADMIN_NAME` | Your name, e.g. `Prashant Patel` |
   | `ADMIN_EMAIL` | Your admin email, e.g. `admin@astroquiz.com` |
   | `ADMIN_PASSWORD` | A strong password you'll use to log in |
   | `AUTO_SEED` | `true` |
   | `SEED_NEW_FILES` | `all` |

2. Save changes — Render will automatically redeploy with these new variables.
3. Watch the **Logs** tab. On this first startup you should see:
   ```
   [bootstrap] Admin account created: admin@astroquiz.com
   [bootstrap] Seeded questions from astronomy_trigonometry.json
   [bootstrap] Seeded questions from astronomy_gravitation.json
   ```
4. Visit your `.onrender.com` URL and log in with the admin email/password you set above.
5. **This is safe to leave configured permanently** — on every future restart or redeploy, the app checks first and does nothing if an admin/questions already exist. It will never duplicate the admin account or wipe existing question data.

   Optional extra security: once logged in, you can remove `ADMIN_PASSWORD` from Render's environment variables (the account already exists in the database at that point, so removing the env var afterward just means it's no longer sitting in your dashboard's env var list in plain text).

6. Confirm everything works: create a student account, log in as that student, and take a full quiz.


---

## Notes on Render's Free Tier

- Free web services **spin down after 15 minutes of inactivity** and take ~30-60 seconds to "wake up" on the next request. This is normal and expected on the free plan — just a one-time delay after idle periods, not a bug.
- Free services get **750 hours/month**, which comfortably covers a single always-on small app.

---

## Updating your deployed app later

Any time you push new commits to `main`, Render automatically rebuilds and redeploys:
```bash
git add .
git commit -m "your change description"
git push
```

If you change `app/models.py` (add/remove a column), remember: `db.create_all()` only adds new tables, it won't alter existing ones. For schema changes after you have real production data, you'd need a migration tool (we intentionally kept this simple for now — see the note in `app/__init__.py`).