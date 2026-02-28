# ============================================================================
# app.py — Application entry point & factory
# Uses the factory pattern so the app can be created with different configs
# (development, production, testing). Run with: flask --app app run --debug
# ============================================================================

import os

from flask import Flask, jsonify, render_template
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import config_by_name
from extensions import db, migrate


def create_app(config_name: str | None = None) -> Flask:
    """Application factory — creates and configures the Flask app."""
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # ---- Initialize extensions ----
    db.init_app(app)       # SQLAlchemy ORM
    migrate.init_app(app, db)  # Alembic migrations
    CORS(app, resources={r"/api/*": {"origins": "*"}})  # Allow cross-origin API calls

    # Rate limiter — prevents brute-force attacks
    Limiter(
        key_func=get_remote_address,
        app=app,
        default_limits=["200 per day", "50 per hour"],
        storage_uri="memory://",
    )

    # ---- Register blueprints ----
    from routes import auth_bp
    app.register_blueprint(auth_bp)  # Mounts all /api/auth/* routes

    # ---- Global error handlers (return JSON instead of HTML) ----
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(429)
    def ratelimit_exceeded(e):
        return jsonify({"error": "Rate limit exceeded. Try again later."}), 429

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error"}), 500

    # ---- Health check endpoint ----
    @app.route("/api/health")
    def health():
        return jsonify({"status": "healthy"}), 200

    # ---- Serve the frontend SPA ----
    @app.route("/")
    def index():
        return render_template("index.html")

    return app


# Create the default app instance (used by `flask --app app run`)
app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
