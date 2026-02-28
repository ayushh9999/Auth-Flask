# ============================================================================
# routes.py — Auth API endpoints (Blueprint)
#
# POST /api/auth/register        → Create a new user account
# POST /api/auth/login            → Authenticate & return JWT tokens
# POST /api/auth/refresh          → Exchange refresh token for new access token
# POST /api/auth/logout           → Revoke all refresh tokens (requires auth)
# PUT  /api/auth/change-password  → Update password (requires auth)
# GET  /api/auth/me               → Get current user profile (requires auth)
# GET  /api/auth/users            → List all users (admin only)
# ============================================================================

from datetime import datetime, timezone

from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import User, RefreshToken
from schemas import (
    RegisterSchema,
    LoginSchema,
    RefreshSchema,
    ChangePasswordSchema,
)
from auth_utils import (
    generate_access_token,
    generate_refresh_token,
    decode_token,
    token_required,
    admin_required,
)

import jwt as pyjwt

# All routes in this blueprint are prefixed with /api/auth
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# Instantiate validation schemas (reused across requests)
register_schema = RegisterSchema()
login_schema = LoginSchema()
refresh_schema = RefreshSchema()
change_password_schema = ChangePasswordSchema()


# ----------  Registration  ----------

@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account."""
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"error": "Missing JSON body"}), 400

    # Validate input against the schema
    try:
        data = register_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    # Make sure both password fields match
    if data["password"] != data["confirm_password"]:
        return jsonify({"error": "Passwords do not match"}), 422

    # Create user and hash the password with bcrypt
    user = User(email=data["email"].lower(), username=data["username"])
    user.set_password(data["password"])

    # Attempt to save — IntegrityError means duplicate email/username
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email or username already exists"}), 409

    return jsonify({"message": "User registered successfully", "user": user.to_dict()}), 201


# ----------  Login  ----------

@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate user credentials and return JWT access + refresh tokens."""
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"error": "Missing JSON body"}), 400

    # Validate input
    try:
        data = login_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    # Look up user by email
    user = User.query.filter_by(email=data["email"].lower()).first()

    # Generic error — don't reveal whether email or password was wrong
    if user is None or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    # Reject deactivated accounts
    if not user.is_active:
        return jsonify({"error": "Account is deactivated"}), 403

    # Record login timestamp
    user.last_login = datetime.now(timezone.utc)
    db.session.commit()

    # Generate token pair
    access_token = generate_access_token(user)
    refresh_token = generate_refresh_token(user)

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict(),
    }), 200


# ----------  Token Refresh  ----------

@auth_bp.route("/refresh", methods=["POST"])
def refresh():
    """Issue a new access token using a valid, non-revoked refresh token."""
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"error": "Missing JSON body"}), 400

    # Validate input
    try:
        data = refresh_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    # Decode the refresh token and verify its type
    try:
        payload = decode_token(data["refresh_token"])
        if payload.get("type") != "refresh":
            return jsonify({"error": "Invalid token type"}), 401
    except pyjwt.ExpiredSignatureError:
        return jsonify({"error": "Refresh token has expired"}), 401
    except pyjwt.InvalidTokenError:
        return jsonify({"error": "Invalid refresh token"}), 401

    # Check the token hasn’t been revoked in the database
    stored = RefreshToken.query.filter_by(token_id=payload["jti"]).first()
    if stored is None or stored.revoked:
        return jsonify({"error": "Refresh token revoked or not found"}), 401

    # Verify the user still exists and is active
    user = db.session.get(User, payload["sub"])
    if user is None or not user.is_active:
        return jsonify({"error": "User not found or inactive"}), 401

    # Issue a fresh access token
    new_access_token = generate_access_token(user)

    return jsonify({"access_token": new_access_token}), 200


# ----------  Logout (revoke refresh tokens)  ----------

@auth_bp.route("/logout", methods=["POST"])
@token_required
def logout(current_user):
    """Revoke all refresh tokens for the current user — ends all sessions."""
    RefreshToken.query.filter_by(user_id=current_user.id, revoked=False).update(
        {"revoked": True}
    )
    db.session.commit()
    return jsonify({"message": "Successfully logged out"}), 200


# ----------  Change Password  ----------

@auth_bp.route("/change-password", methods=["PUT"])
@token_required
def change_password(current_user):
    """Change password: verifies current, sets new, revokes all sessions."""
    json_data = request.get_json(silent=True)
    if not json_data:
        return jsonify({"error": "Missing JSON body"}), 400

    # Validate input
    try:
        data = change_password_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    # Verify the current password is correct
    if not current_user.check_password(data["current_password"]):
        return jsonify({"error": "Current password is incorrect"}), 401

    # Confirm new password fields match
    if data["new_password"] != data["confirm_new_password"]:
        return jsonify({"error": "New passwords do not match"}), 422

    # Hash and save the new password
    current_user.set_password(data["new_password"])

    # Revoke all refresh tokens so old sessions can’t be used
    RefreshToken.query.filter_by(user_id=current_user.id, revoked=False).update(
        {"revoked": True}
    )
    db.session.commit()

    return jsonify({"message": "Password changed successfully"}), 200


# ----------  Current User Profile  ----------

@auth_bp.route("/me", methods=["GET"])
@token_required
def me(current_user):
    """Return the authenticated user’s profile data."""
    return jsonify({"user": current_user.to_dict()}), 200


# ----------  Admin: list all users  ----------

@auth_bp.route("/users", methods=["GET"])
@token_required
@admin_required
def list_users(current_user):
    """Admin-only: paginated list of all registered users."""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    pagination = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "users": [u.to_dict() for u in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "pages": pagination.pages,
    }), 200
