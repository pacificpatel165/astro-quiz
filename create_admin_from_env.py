"""
Non-interactive version of create_admin.py, for creating the first admin
account in production (e.g. via Render's Shell tab), where interactive
getpass() prompts don't work reliably over a web-based terminal.

Usage (Render Shell, or any environment with these env vars set):
    ADMIN_NAME="Your Name" ADMIN_EMAIL="you@example.com" ADMIN_PASSWORD="temp-password" \
        python create_admin_from_env.py

For local development, prefer the interactive create_admin.py instead.
"""
import os
from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    name = os.environ.get("ADMIN_NAME")
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")

    if not all([name, email, password]):
        print("ERROR: Set ADMIN_NAME, ADMIN_EMAIL, and ADMIN_PASSWORD environment variables first.")
        print('Example: ADMIN_NAME="Admin" ADMIN_EMAIL="admin@example.com" ADMIN_PASSWORD="changeme123" python create_admin_from_env.py')
        raise SystemExit(1)

    email = email.strip().lower()

    if User.query.filter_by(email=email).first():
        print(f"A user with email {email} already exists. Aborting.")
    else:
        admin = User(name=name.strip(), email=email, role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin account created: {email}")
        print("IMPORTANT: change this password after first login if it was shared in plain text.")
