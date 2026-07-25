from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.progress.service import get_progress_summary

progress_bp = Blueprint("progress", __name__, url_prefix="/progress")


@progress_bp.route("/")
@login_required
def dashboard():
    summary = get_progress_summary(current_user.id)
    return render_template(
        "progress/dashboard.html",
        summary=summary,
        student=current_user,
        admin_view=False,
    )
