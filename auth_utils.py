# ============================================================================
# auth_utils.py — JWT token helpers & route-protection decorators
# - generate_access_token()  → short-lived JWT for API access
# - generate_refresh_token() → long-lived JWT stored in DB (revocable)
# - @token_required           → protects routes, injects current_user
# - @admin_required            → restricts routes to admin users
# ============================================================================

import uuid
from datetime import datetime, timezone, timedelta
from functools import wraps

import jwt
from flask import request, jsonify, current_app

from extensions import db
from models import User, RefreshToken


# ---------------------------------------------------------------------------
# Token generation & decoding
# ---------------------------------------------------------------------------

def generate_access_token(user: User) -> str:
    """Create a short-lived JWT access token (default 15 min)."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),           # Subject — identifies the user
        "username": user.username,
        "is_admin": user.is_admin,
        "iat": now,                     # Issued at
        "exp": now + current_app.config["JWT_ACCESS_TOKEN_EXPIRES"],  # Expiry
        "type": "access",              # Distinguishes from refresh tokens
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


def generate_refresh_token(user: User) -> str:
    """Create a long-lived refresh token (default 30 days) and save it to DB."""
    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())  # Unique token ID for revocation tracking
    expires = now + current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]

    payload = {
        "sub": str(user.id),
        "jti": jti,      # JWT ID — stored in DB for revocation
        "iat": now,
        "exp": expires,
        "type": "refresh",
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )

    # Persist token reference in DB so it can be revoked on logout
    ref = RefreshToken(token_id=jti, user_id=user.id, expires_at=expires)
    db.session.add(ref)
    db.session.commit()

    return token


def decode_token(token: str) -> dict:
    """Decode a JWT and return its payload. Raises on expiry or tampering."""
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET_KEY"],
        algorithms=[current_app.config["JWT_ALGORITHM"]],
    )


# ---------------------------------------------------------------------------
# Route-protection decorators
# ---------------------------------------------------------------------------

def token_required(f):
    """Decorator: requires a valid Bearer access token. Injects current_user."""

    @wraps(f)
    def decorated(*args, **kwargs):
        # Extract token from "Authorization: Bearer <token>" header
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]
        try:
            payload = decode_token(token)
            if payload.get("type") != "access":
                return jsonify({"error": "Invalid token type"}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        # Look up the user and verify they’re still active
        current_user = db.session.get(User, payload["sub"])
        if current_user is None or not current_user.is_active:
            return jsonify({"error": "User not found or inactive"}), 401

        # Pass the user object to the wrapped route function
        return f(current_user, *args, **kwargs)

    return decorated


def admin_required(f):
    """Decorator: restricts access to admin users. Stack after @token_required."""

    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user.is_admin:
            return jsonify({"error": "Admin privileges required"}), 403
        return f(current_user, *args, **kwargs)

    return decorated
