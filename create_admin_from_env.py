"""
Manual/one-off way to create an admin account from environment variables.

NOTE: For your *first* admin account on Render's free tier, you don't need
this script at all - just set ADMIN_NAME/ADMIN_EMAIL/ADMIN_PASSWORD and
AUTO_SEED=true as environment variables in the Render dashboard, and the
app creates the account automatically on startup (see app/bootstrap.py
and DEPLOYMENT.md). No Shell access required.

This script is kept around for the rare case you want to create an
*additional* admin later from a local machine pointed at the production
DATABASE_URL, or if you ever have shell access available.

Usage:
    ADMIN_NAME="Your Name" ADMIN_EMAIL="you@example.com" ADMIN_PASSWORD="temp-password" \
        python create_admin_from_env.py
"""

from app import create_app
from app.bootstrap import create_admin_if_configured

app = create_app()

with app.app_context():
    create_admin_if_configured()
