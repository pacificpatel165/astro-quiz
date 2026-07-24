"""
Bootstrap logic that can run automatically when the app starts up in
production (no Shell access needed on Render's free tier), controlled
entirely by environment variables. Also reused by the local dev scripts
(create_admin.py, seed_data/load_seed_data.py).

Both functions below are SAFE TO RUN ON EVERY APP STARTUP:
- create_admin_if_configured(): only creates an admin if ADMIN_EMAIL/
  ADMIN_PASSWORD/ADMIN_NAME are set AND that email doesn't already exist.
- seed_questions_if_empty(): only loads seed JSON if there are ZERO
  subjects in the DB yet. Once seeded, it never touches the DB again on
  subsequent restarts/redeploys - this protects real student progress
  data from ever being wiped by an automatic restart.
"""
import json
import os

from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Subject, Topic, Question, Option, User

SEED_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "seed_data")
SEED_FILES = [
    "astronomy_trigonometry.json",
    "astronomy_gravitation.json",
]


def create_admin_if_configured():
    """Create an admin account from ADMIN_NAME/ADMIN_EMAIL/ADMIN_PASSWORD
    env vars, if set and that account doesn't already exist. No-op otherwise."""
    name = os.environ.get("ADMIN_NAME")
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")

    if not all([name, email, password]):
        return  # not configured - silently skip, this is expected for most restarts

    email = email.strip().lower()

    if User.query.filter_by(email=email).first():
        return  # already exists, nothing to do

    admin = User(name=name.strip(), email=email, role="admin")
    admin.set_password(password)
    db.session.add(admin)
    try:
        db.session.commit()
        print(f"[bootstrap] Admin account created: {email}")
    except IntegrityError:
        # Two workers started at the same instant and both tried to create it - harmless.
        db.session.rollback()


def load_seed_file(filepath):
    """Load one seed JSON file into the DB. If a topic already exists,
    replaces its questions (used for local dev re-seeding after edits)."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    for subject_data in data["subjects"]:
        subject = Subject.query.filter_by(name=subject_data["name"]).first()
        if not subject:
            subject = Subject(name=subject_data["name"])
            db.session.add(subject)
            db.session.flush()

        for topic_data in subject_data["topics"]:
            topic = Topic.query.filter_by(subject_id=subject.id, name=topic_data["name"]).first()

            if topic:
                Question.query.filter_by(topic_id=topic.id).delete()
                db.session.flush()
            else:
                topic = Topic(
                    subject_id=subject.id,
                    name=topic_data["name"],
                    class_level=topic_data["class_level"],
                    description=topic_data.get("description", ""),
                )
                db.session.add(topic)
                db.session.flush()

            for q_data in topic_data["questions"]:
                question = Question(
                    topic_id=topic.id,
                    question_text=q_data["question_text"],
                    difficulty=q_data.get("difficulty", "medium"),
                    hint_text=q_data.get("hint_text", ""),
                    explanation_text=q_data.get("explanation_text", ""),
                )
                db.session.add(question)
                db.session.flush()

                for opt_data in q_data["options"]:
                    db.session.add(Option(
                        question_id=question.id,
                        option_text=opt_data["text"],
                        is_correct=opt_data["is_correct"],
                    ))

    db.session.commit()


def seed_questions_if_empty():
    """Auto-load the seed question bank ONLY if the DB has zero subjects.
    Safe to call on every startup - never overwrites existing production data."""
    if Subject.query.first():
        return  # already seeded at some point - never touch it again automatically

    for filename in SEED_FILES:
        filepath = os.path.join(SEED_DIR, filename)
        if os.path.exists(filepath):
            load_seed_file(filepath)
            print(f"[bootstrap] Seeded questions from {filename}")
