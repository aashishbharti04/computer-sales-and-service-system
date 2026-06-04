"""Pytest fixtures — every test gets a fresh in-memory SQLite database."""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

# Point everything at an isolated in-memory DB *before* any css_system import.
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-test-secret-key")
os.environ.setdefault("FLASK_ENV", "development")
os.environ.setdefault("ADMIN_USERNAME", "admin")
os.environ.setdefault("ADMIN_PASSWORD", "admin")

from css_system import db as db_module
from css_system.config import get_settings
from css_system.services import init_db_for_dev
from css_system.web.app import create_app


@pytest.fixture(autouse=True)
def _fresh_db() -> Iterator[None]:
    """Each test gets an isolated SQLAlchemy engine + freshly-created schema."""
    get_settings.cache_clear()
    db_module.reset_engine_for_tests()
    init_db_for_dev()
    yield
    db_module.reset_engine_for_tests()


@pytest.fixture
def app():
    application = create_app(testing=True)
    application.config["WTF_CSRF_ENABLED"] = False
    return application


@pytest.fixture
def client(app):
    return app.test_client()
