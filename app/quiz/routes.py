from flask import Blueprint, render_template
from flask_login import login_required

from app.models import Subject

quiz_bp = Blueprint("quiz", __name__, url_prefix="/quiz")


@quiz_bp.route("/topics")
@login_required
def choose_topic():
    subjects = Subject.query.all()
    # NOTE: This is a placeholder view for Step 1 (scaffold).
    # Full flashcard quiz engine (question selection, MCQ submit,
    # hints, explanation panel) will be built in Step 5.
    return render_template("quiz/choose_topic.html", subjects=subjects)
