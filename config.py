import os

from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, ".env"))


class Config:
    """Base config. Reads from environment variables so the same code
    works locally (SQLite) and in production (Postgres on Neon/Render)."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # DATABASE_URL is set in production (Render env vars) to a Postgres URL.
    # Locally, if it's not set, we fall back to a SQLite file.
    _db_url = os.environ.get("DATABASE_URL")
    if _db_url and _db_url.startswith("postgres://"):
        # Render/Neon sometimes give old-style "postgres://" — SQLAlchemy needs "postgresql://"
        _db_url = _db_url.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_DATABASE_URI = (
        _db_url or f"sqlite:///{os.path.join(basedir, 'instance', 'astro_quiz.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Number of flashcard questions served per quiz session
    QUESTIONS_PER_QUIZ = 15
