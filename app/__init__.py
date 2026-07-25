import os

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Make sure instance/ folder exists (for local SQLite file)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"

    from app import models

    # Automatically create any missing tables on startup.
    # NOTE: this only ADDS tables/columns that don't exist yet - it will
    # NOT alter an existing table if you change a model later. In that
    # case, simplest fix for a dev project: delete instance/astro_quiz.db
    # and restart, and it will be recreated fresh from models.py.
    with app.app_context():
        db.create_all()

        from app.bootstrap import (
            create_admin_if_configured,
            ensure_base_subjects,
            seed_new_topics_from_env,
            seed_questions_if_empty,
        )

        # Only runs if ADMIN_NAME/ADMIN_EMAIL/ADMIN_PASSWORD env vars are set,
        # and only creates the account if it doesn't already exist.
        create_admin_if_configured()

        # Only runs if AUTO_SEED=true is set, and only if the DB has zero
        # subjects (so it never overwrites real data on a later restart).
        if os.environ.get("AUTO_SEED", "false").lower() == "true":
            seed_questions_if_empty()

        # Only runs if SEED_NEW_FILES is set - lets us load new (or reload
        # existing) topics into an already-populated production DB without
        # shell access. Set to "all" to reload every file in SEED_FILES, or
        # a comma-separated list of specific filenames. Never touches users.
        seed_new_topics_from_env()

        # Always safe to run - only adds missing Subject rows (Mathematics,
        # Physics, Chemistry, Astronomy), never touches existing data. This
        # is what keeps the Subject dropdown showing all 4 options even
        # before every subject has authored topics.
        ensure_base_subjects()

    @login_manager.user_loader
    def load_user(user_id):
        return models.User.query.get(int(user_id))

    # Register blueprints
    from app.admin.routes import admin_bp
    from app.auth.routes import auth_bp
    from app.progress.routes import progress_bp
    from app.quiz.routes import quiz_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(progress_bp)

    # Simple root route -> redirect based on login/role
    from flask import redirect, url_for
    from flask_login import current_user

    @app.route("/")
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))
        if current_user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("quiz.choose_topic"))

    return app
