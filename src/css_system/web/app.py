"""Flask application factory."""

from __future__ import annotations

from datetime import UTC, datetime

from flask import Flask, render_template
from flask_compress import Compress
from flask_wtf.csrf import CSRFProtect

from ..config import get_settings
from ..services import init_db_for_dev
from .routes import admin, complaints, home, ratings, sales, service

csrf = CSRFProtect()
compress = Compress()


def create_app(*, testing: bool = False) -> Flask:
    settings = get_settings()
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.update(
        SECRET_KEY=settings.secret_key,
        WTF_CSRF_TIME_LIMIT=None,
        TESTING=testing,
        SEND_FILE_MAX_AGE_DEFAULT=60 * 60 * 24 * 7,  # 1 week static cache
        JSON_SORT_KEYS=False,
        APP_NAME=settings.app_name,
        CONTACT_EMAIL=settings.contact_email,
    )

    csrf.init_app(app)
    compress.init_app(app)

    app.register_blueprint(home.bp)
    app.register_blueprint(sales.bp, url_prefix="/sales")
    app.register_blueprint(service.bp, url_prefix="/service")
    app.register_blueprint(complaints.bp, url_prefix="/complaints")
    app.register_blueprint(ratings.bp, url_prefix="/ratings")
    app.register_blueprint(admin.bp, url_prefix="/admin")

    @app.context_processor
    def inject_globals() -> dict:
        return {
            "app_name": settings.app_name,
            "contact_email": settings.contact_email,
            "current_year": datetime.now(UTC).year,
        }

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_e):
        return render_template("errors/500.html"), 500

    # Dev convenience: auto-create tables when using SQLite (idempotent, no-op
    # if tables already exist). Production uses Alembic instead.
    if settings.database_url.startswith("sqlite"):
        init_db_for_dev()

    return app
