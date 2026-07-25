import random
from datetime import UTC, datetime

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.models import (
    AttemptAnswer,
    Option,
    Question,
    QuestionFeedback,
    QuizAttempt,
    Subject,
    Topic,
    TopicFeedback,
)

quiz_bp = Blueprint("quiz", __name__, url_prefix="/quiz")


def _session_key(attempt_id):
    return f"quiz_attempt_{attempt_id}_question_ids"


@quiz_bp.route("/topics")
@login_required
def choose_topic():
    subjects = Subject.query.order_by(Subject.name).all()
    selected_id = request.args.get("subject", type=int)
    if not selected_id and subjects:
        selected_id = subjects[0].id
    selected_subject = next((s for s in subjects if s.id == selected_id), None)
    return render_template(
        "quiz/choose_topic.html",
        subjects=subjects,
        selected_subject=selected_subject,
    )


@quiz_bp.route("/intro/<int:topic_id>")
@login_required
def topic_intro(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    return render_template("quiz/topic_intro.html", topic=topic)


@quiz_bp.route("/revise/<int:topic_id>")
@login_required
def revise(topic_id):
    topic = Topic.query.get_or_404(topic_id)

    pastel_palette = [
        "#FFE1E6",  # soft pink
        "#E1F0FF",  # soft blue
        "#E3FFE6",  # soft green
        "#FFF6D9",  # soft yellow
        "#F0E1FF",  # soft purple
        "#E1FFF7",  # soft teal
        "#FFE9D6",  # soft orange
        "#F4E1FF",  # soft lavender
    ]
    cards = topic.flashcards
    if len(cards) <= len(pastel_palette):
        colors = random.sample(pastel_palette, len(cards))
    else:
        colors = [random.choice(pastel_palette) for _ in cards]
    cards_with_colors = list(zip(cards, colors))

    return render_template(
        "quiz/revise.html", topic=topic, cards_with_colors=cards_with_colors
    )


@quiz_bp.route("/start/<int:topic_id>")
@login_required
def start_quiz(topic_id):
    topic = Topic.query.get_or_404(topic_id)

    all_question_ids = [q.id for q in Question.query.filter_by(topic_id=topic.id).all()]
    if not all_question_ids:
        flash("This topic doesn't have any questions yet.", "warning")
        return redirect(url_for("quiz.choose_topic"))

    limit = 20  # serve at most 20, at least however many exist if fewer
    selected_ids = random.sample(all_question_ids, min(limit, len(all_question_ids)))

    attempt = QuizAttempt(
        student_id=current_user.id,
        topic_id=topic.id,
        total_questions=len(selected_ids),
        score=0,
    )
    db.session.add(attempt)
    db.session.commit()

    # Store the question order for this attempt in the session
    session[_session_key(attempt.id)] = selected_ids

    return redirect(url_for("quiz.show_question", attempt_id=attempt.id, index=1))


@quiz_bp.route(
    "/attempt/<int:attempt_id>/question/<int:index>", methods=["GET", "POST"]
)
@login_required
def show_question(attempt_id, index):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.student_id != current_user.id:
        abort(403)

    question_ids = session.get(_session_key(attempt_id))
    if not question_ids:
        flash("Your quiz session expired. Please start again.", "warning")
        return redirect(url_for("quiz.choose_topic"))

    if index < 1 or index > len(question_ids):
        return redirect(url_for("quiz.results", attempt_id=attempt_id))

    question_id = question_ids[index - 1]
    question = Question.query.get_or_404(question_id)

    shuffled_options = list(question.options)
    random.shuffle(shuffled_options)

    existing_answer = AttemptAnswer.query.filter_by(
        attempt_id=attempt_id, question_id=question_id
    ).first()

    # Handle answer submission
    if request.method == "POST" and not existing_answer:
        selected_option_id = request.form.get("selected_option_id")
        if not selected_option_id:
            flash("Please select an answer before submitting.", "warning")
            return render_template(
                "quiz/flashcard.html",
                attempt=attempt,
                question=question,
                options=shuffled_options,
                index=index,
                total=len(question_ids),
                answer=None,
            )

        selected_option = Option.query.get_or_404(int(selected_option_id))
        is_correct = selected_option.is_correct

        answer = AttemptAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_option_id=selected_option.id,
            is_correct=is_correct,
        )
        db.session.add(answer)

        if is_correct:
            attempt.score += 1
        db.session.commit()

        existing_answer = answer

    return render_template(
        "quiz/flashcard.html",
        attempt=attempt,
        question=question,
        options=shuffled_options,
        index=index,
        total=len(question_ids),
        answer=existing_answer,
    )


@quiz_bp.route("/attempt/<int:attempt_id>/results")
@login_required
def results(attempt_id):

    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.student_id != current_user.id:
        abort(403)

    if not attempt.completed_at:
        attempt.completed_at = datetime.now(UTC)
        db.session.commit()

    session.pop(_session_key(attempt_id), None)

    return render_template("quiz/results.html", attempt=attempt)


@quiz_bp.route("/question/<int:question_id>/feedback", methods=["POST"])
@login_required
def submit_question_feedback(question_id):
    """Student submits a question/feedback about a specific MCQ. Deliberately
    independent of quiz session state (only needs question_id) so it can
    never break due to an expired session."""
    _ = Question.query.get_or_404(question_id)
    message = request.form.get("message", "").strip()

    if not message:
        flash("Please enter a message before submitting.", "warning")
    else:
        feedback = QuestionFeedback(
            student_id=current_user.id,
            question_id=question_id,
            message=message,
        )
        db.session.add(feedback)
        db.session.commit()
        flash("Thanks! Your question has been sent to the admin.", "success")

    next_url = request.form.get("next") or url_for("quiz.choose_topic")
    return redirect(next_url)


@quiz_bp.route("/topic/<int:topic_id>/feedback", methods=["GET", "POST"])
@login_required
def topic_feedback_form(topic_id):
    """A dedicated page (not an inline collapse) for general feedback about
    a topic - anything not tied to one specific question. Being a real page
    means the form is always immediately visible, no scrolling required."""
    topic = Topic.query.get_or_404(topic_id)

    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if not message:
            flash("Please enter a message before submitting.", "warning")
        else:
            feedback = TopicFeedback(
                student_id=current_user.id,
                topic_id=topic_id,
                message=message,
            )
            db.session.add(feedback)
            db.session.commit()
            flash("Thanks! Your feedback has been sent to the admin.", "success")
            return redirect(url_for("quiz.topic_intro", topic_id=topic_id))

    return render_template("quiz/topic_feedback.html", topic=topic)
