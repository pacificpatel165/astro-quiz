from flask import Blueprint, render_template
from flask_login import login_required

progress_bp = Blueprint("progress", __name__, url_prefix="/progress")


@progress_bp.route("/")
@login_required
def dashboard():
    # NOTE: Placeholder for Step 1. Full progress dashboard
    # (accuracy %, weak topics, attempt history) built in Step 6.
    return render_template("progress/dashboard.html")
