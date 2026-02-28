# ============================================================================
# models.py — Database models (User & RefreshToken)
# Passwords are hashed with bcrypt. UUIDs are stored as strings for
# cross-database compatibility (PostgreSQL + SQLite for tests).
# ============================================================================

import uuid
from datetime import datetime, timezone

import bcrypt

from extensions import db


def generate_uuid() -> str:
    """Generate a random UUID string for use as a primary key."""
    return str(uuid.uuid4())


class User(db.Model):
    """Represents a registered user account."""

    __tablename__ = "users"

    # Primary key — UUID stored as a 36-char string
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)

    # Unique credentials
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)

    # bcrypt-hashed password (never stored in plain text)
    password_hash = db.Column(db.String(255), nullable=False)

    # Account status flags
    is_active = db.Column(db.Boolean, default=True, nullable=False)   # Can be deactivated by admin
    is_admin = db.Column(db.Boolean, default=False, nullable=False)   # Grants access to admin-only routes

    # Timestamps
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),  # Auto-updates on any change
        nullable=False,
    )
    last_login = db.Column(db.DateTime(timezone=True), nullable=True)

    # One user can have many refresh tokens (one-to-many)
    refresh_tokens = db.relationship(
        "RefreshToken", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        """Hash the plain-text password with bcrypt and store it."""
        salt = bcrypt.gensalt(rounds=12)
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), salt
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        """Return True if the given password matches the stored hash."""
        return bcrypt.checkpw(
            password.encode("utf-8"),
            self.password_hash.encode("utf-8"),
        )

    def to_dict(self) -> dict:
        """Serialize user to a JSON-safe dictionary (excludes password)."""
        return {
            "id": str(self.id),
            "email": self.email,
            "username": self.username,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }

    def __repr__(self):
        return f"<User {self.username}>"


class RefreshToken(db.Model):
    """Persisted refresh token — allows server-side revocation."""

    __tablename__ = "refresh_tokens"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Matches the 'jti' (JWT ID) claim inside the refresh JWT
    token_id = db.Column(db.String(36), unique=True, nullable=False, index=True)

    # Which user this token belongs to
    user_id = db.Column(
        db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    revoked = db.Column(db.Boolean, default=False, nullable=False)  # Set True on logout
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self):
        return f"<RefreshToken {self.token_id}>"
