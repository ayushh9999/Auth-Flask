# ============================================================================
# config.py — Application configuration
# Loads settings from environment variables (.env) with sensible defaults.
# ============================================================================

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file into os.environ
load_dotenv()


class Config:
    """Base configuration shared across all environments."""

    # Flask secret key (used for session signing)
    SECRET_KEY = os.getenv("SECRET_KEY", os.urandom(32).hex())

    # Separate secret for signing JWT tokens
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.urandom(32).hex())

    # Access token lifespan — short-lived for security (default: 15 min)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", 15))
    )

    # Refresh token lifespan — long-lived for convenience (default: 30 days)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_DAYS", 30))
    )

    # Algorithm used to sign JWTs
    JWT_ALGORITHM = "HS256"

    # PostgreSQL connection string
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/flask_auth",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # Disable event tracking (saves memory)

    # bcrypt cost factor — higher = slower but more secure
    BCRYPT_LOG_ROUNDS = int(os.getenv("BCRYPT_LOG_ROUNDS", 12))

    # Default rate limits applied to all routes
    RATELIMIT_DEFAULT = "200 per day;50 per hour"


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific settings."""
    DEBUG = False


class TestingConfig(Config):
    """Testing config — uses in-memory SQLite so no real DB is needed."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


# Map string names to config classes (used by the app factory)
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
