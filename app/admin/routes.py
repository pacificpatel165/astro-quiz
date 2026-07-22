from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from app.models import User
from app.admin.forms import CreateStudentForm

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
    students = User.query.filter_by(role="student").order_by(User.created_at.desc()).all()
    return render_template("admin/dashboard.html", students=students)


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

        flash(f"Student account created for {student.name} ({student.email}).", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/create_student.html", form=form)
