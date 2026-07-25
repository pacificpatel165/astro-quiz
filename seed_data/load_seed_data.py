"""
Loads question bank JSON files from seed_data/ into the database.
For LOCAL DEVELOPMENT use - always reloads/replaces questions for any
topic found in the JSON files, so editing a JSON and re-running this
is the normal workflow when you're actively writing questions.

Run with:  uv run python seed_data/load_seed_data.py

(In production, seeding instead happens automatically and only once,
via AUTO_SEED=true - see app/bootstrap.py and DEPLOYMENT.md.)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.bootstrap import SEED_DIR, SEED_FILES, load_seed_file
from app.models import Question, Subject


def main():
    app = create_app()
    with app.app_context():
        for filename in SEED_FILES:
            filepath = os.path.join(SEED_DIR, filename)
            if not os.path.exists(filepath):
                print(f"WARNING: {filename} not found, skipping.")
                continue
            print(f"Loading {filename}...")
            load_seed_file(filepath)

        print("\n=== Seed Summary ===")
        for subject in Subject.query.all():
            print(f"Subject: {subject.name}")
            for topic in subject.topics:
                q_count = Question.query.filter_by(topic_id=topic.id).count()
                print(
                    f"  - {topic.name} (Class {topic.class_level}): {q_count} questions"
                )


if __name__ == "__main__":
    main()
