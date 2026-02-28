# ============================================================================
# extensions.py — Shared extension instances
# Created here (not in app.py) to avoid circular imports.
# Initialized with the app inside create_app() via .init_app().
# ============================================================================

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()    # ORM — provides db.Model, db.session, etc.
migrate = Migrate()  # Alembic integration for database migrations
