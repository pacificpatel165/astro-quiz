"""
Loads question bank JSON files from seed_data/ into the database.

Run with:  uv run python seed_data/load_seed_data.py

Safe to re-run: for any topic found in the JSON files, it deletes
that topic's existing questions/options first, then reloads them fresh.
This means editing a JSON file and re-running this script is the normal
way to update your question bank during development.
"""
import json
import os
import sys

# Allow running this script directly (adds project root to path)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Subject, Topic, Question, Option

SEED_DIR = os.path.dirname(os.path.abspath(__file__))

# List every seed JSON file to load here
SEED_FILES = [
    "astronomy_trigonometry.json",
    "astronomy_gravitation.json",
]


def load_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    for subject_data in data["subjects"]:
        subject = Subject.query.filter_by(name=subject_data["name"]).first()
        if not subject:
            subject = Subject(name=subject_data["name"])
            db.session.add(subject)
            db.session.flush()  # get subject.id before using it below
            print(f"  Created subject: {subject.name}")
        else:
            print(f"  Using existing subject: {subject.name}")

        for topic_data in subject_data["topics"]:
            topic = Topic.query.filter_by(
                subject_id=subject.id, name=topic_data["name"]
            ).first()

            if topic:
                # Wipe existing questions for this topic so re-running is safe
                print(f"    Topic '{topic.name}' exists - replacing its questions...")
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
                print(f"    Created topic: {topic.name} (Class {topic.class_level})")

            question_count = 0
            for q_data in topic_data["questions"]:
                question = Question(
                    topic_id=topic.id,
                    question_text=q_data["question_text"],
                    difficulty=q_data.get("difficulty", "medium"),
                    hint_text=q_data.get("hint_text", ""),
                    explanation_text=q_data.get("explanation_text", ""),
                )
                db.session.add(question)
                db.session.flush()  # get question.id

                for opt_data in q_data["options"]:
                    option = Option(
                        question_id=question.id,
                        option_text=opt_data["text"],
                        is_correct=opt_data["is_correct"],
                    )
                    db.session.add(option)

                question_count += 1

            print(f"      -> Loaded {question_count} questions")

    db.session.commit()


def main():
    app = create_app()
    with app.app_context():
        for filename in SEED_FILES:
            filepath = os.path.join(SEED_DIR, filename)
            if not os.path.exists(filepath):
                print(f"WARNING: {filename} not found, skipping.")
                continue
            print(f"Loading {filename}...")
            load_file(filepath)

        # Summary
        print("\n=== Seed Summary ===")
        for subject in Subject.query.all():
            print(f"Subject: {subject.name}")
            for topic in subject.topics:
                q_count = Question.query.filter_by(topic_id=topic.id).count()
                print(f"  - {topic.name} (Class {topic.class_level}): {q_count} questions")


if __name__ == "__main__":
    main()
