from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.admin.forms import CreateStudentForm
from app.models import QuestionFeedback, TopicFeedback, User
from app.progress.service import get_progress_summary

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Admin access required.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    students = (
        User.query.filter_by(role="student").order_by(User.created_at.desc()).all()
    )
    unresolved_feedback_count = (
        QuestionFeedback.query.filter_by(is_resolved=False).count()
        + TopicFeedback.query.filter_by(is_resolved=False).count()
    )
    return render_template(
        "admin/dashboard.html",
        students=students,
        unresolved_feedback_count=unresolved_feedback_count,
    )


@admin_bp.route("/students/new", methods=["GET", "POST"])
@login_required
@admin_required
def create_student():
    form = CreateStudentForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        if User.query.filter_by(email=email).first():
            flash("A user with that email already exists.", "danger")
            return render_template("admin/create_student.html", form=form)

        student = User(
            name=form.name.data.strip(),
            email=email,
            role="student",
            class_level=form.class_level.data,
        )
        student.set_password(form.password.data)
        db.session.add(student)
        db.session.commit()

        flash(
            f"Student account created for {student.name} ({student.email}).", "success"
        )
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/create_student.html", form=form)


@admin_bp.route("/students/<int:student_id>/progress")
@login_required
@admin_required
def student_progress(student_id):
    student = User.query.filter_by(id=student_id, role="student").first_or_404()
    summary = get_progress_summary(student.id)
    return render_template(
        "progress/dashboard.html", summary=summary, student=student, admin_view=True
    )


@admin_bp.route("/feedback")
@login_required
@admin_required
def feedback_inbox():
    """Merges both feedback types (per-question and topic-level) into one
    combined, consistently-shaped inbox, sorted newest first. Each item
    always carries a topic for context; question-type items additionally
    carry the exact question text, so admin always knows exactly where
    feedback came from."""
    combined = []

    for fb in QuestionFeedback.query.all():
        combined.append(
            {
                "id": fb.id,
                "type": "question",
                "student": fb.student,
                "topic": fb.question.topic,
                "question_text": fb.question.question_text,
                "message": fb.message,
                "created_at": fb.created_at,
                "is_resolved": fb.is_resolved,
            }
        )

    for fb in TopicFeedback.query.all():
        combined.append(
            {
                "id": fb.id,
                "type": "topic",
                "student": fb.student,
                "topic": fb.topic,
                "question_text": None,
                "message": fb.message,
                "created_at": fb.created_at,
                "is_resolved": fb.is_resolved,
            }
        )

    unresolved = sorted(
        (c for c in combined if not c["is_resolved"]),
        key=lambda c: c["created_at"],
        reverse=True,
    )
    resolved = sorted(
        (c for c in combined if c["is_resolved"]),
        key=lambda c: c["created_at"],
        reverse=True,
    )[:50]

    return render_template(
        "admin/feedback.html", unresolved=unresolved, resolved=resolved
    )


@admin_bp.route("/feedback/<feedback_type>/<int:feedback_id>/resolve", methods=["POST"])
@login_required
@admin_required
def resolve_feedback(feedback_type, feedback_id):
    if feedback_type == "question":
        feedback = QuestionFeedback.query.get_or_404(feedback_id)
    elif feedback_type == "topic":
        feedback = TopicFeedback.query.get_or_404(feedback_id)
    else:
        abort(404)

    feedback.is_resolved = True
    db.session.commit()
    flash("Marked as resolved.", "success")
    return redirect(url_for("admin.feedback_inbox"))
