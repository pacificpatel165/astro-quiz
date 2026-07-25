"""
One-time script to create the first admin account.
Run with:  python create_admin.py
"""

from getpass import getpass

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    print("=== Create Admin Account ===")
    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password: ")

    if User.query.filter_by(email=email).first():
        print(f"A user with email {email} already exists. Aborting.")
    else:
        admin = User(name=name, email=email, role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin account created: {email}")
