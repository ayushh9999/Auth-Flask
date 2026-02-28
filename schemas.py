# ============================================================================
# schemas.py — Input validation schemas (Marshmallow)
# Each schema defines the expected shape and rules for incoming JSON data.
# Invalid input is rejected with helpful error messages before hitting the DB.
# ============================================================================

from marshmallow import Schema, fields, validate, validates, ValidationError


class RegisterSchema(Schema):
    """Validates registration input: email, username, password, confirm."""

    email = fields.Email(required=True, load_only=True)
    username = fields.String(
        required=True,
        load_only=True,
        validate=[
            validate.Length(min=3, max=80),
            validate.Regexp(
                r"^[a-zA-Z0-9_]+$",
                error="Username must contain only letters, numbers, and underscores.",
            ),
        ],
    )
    password = fields.String(
        required=True,
        load_only=True,
        validate=[
            validate.Length(min=8, max=128),  # Minimum 8 characters
        ],
    )
    confirm_password = fields.String(required=True, load_only=True)

    @validates("password")
    def validate_password_strength(self, value):
        """Enforce strong password: uppercase + lowercase + digit + special char."""
        errors = []
        if not any(c.isupper() for c in value):
            errors.append("Password must contain at least one uppercase letter.")
        if not any(c.islower() for c in value):
            errors.append("Password must contain at least one lowercase letter.")
        if not any(c.isdigit() for c in value):
            errors.append("Password must contain at least one digit.")
        if not any(c in "!@#$%^&*()_+-=[]{}|;:',.<>?/" for c in value):
            errors.append("Password must contain at least one special character.")
        if errors:
            raise ValidationError(errors)


class LoginSchema(Schema):
    """Validates login input: email + password."""

    email = fields.Email(required=True, load_only=True)
    password = fields.String(required=True, load_only=True)


class RefreshSchema(Schema):
    """Validates token refresh input: refresh_token string."""

    refresh_token = fields.String(required=True, load_only=True)


class ChangePasswordSchema(Schema):
    """Validates password change input: current + new + confirm."""

    current_password = fields.String(required=True, load_only=True)
    new_password = fields.String(
        required=True,
        load_only=True,
        validate=[validate.Length(min=8, max=128)],
    )
    confirm_new_password = fields.String(required=True, load_only=True)
