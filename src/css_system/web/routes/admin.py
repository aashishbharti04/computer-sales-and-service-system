"""Tiny admin area — sees all sales, services, complaints, ratings.

Auth: a single env-configured user via HTTP Basic. Intentionally simple — the
project doesn't justify a full user model yet, but the door is opened cleanly.
"""

from __future__ import annotations

from functools import wraps
from hmac import compare_digest

from flask import Blueprint, Response, render_template, request

from ...config import get_settings
from ...db import session_scope
from ...services import (
    list_complaints,
    list_ratings,
    list_sales,
    list_service_requests,
    rating_summary,
)

bp = Blueprint("admin", __name__)


def _check_auth(username: str, password: str) -> bool:
    settings = get_settings()
    return compare_digest(username, settings.admin_username) and compare_digest(
        password, settings.admin_password
    )


def _challenge() -> Response:
    return Response(
        "Authentication required.",
        401,
        {"WWW-Authenticate": 'Basic realm="Admin"'},
    )


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        auth = request.authorization
        if not auth or not _check_auth(auth.username or "", auth.password or ""):
            return _challenge()
        return view(*args, **kwargs)

    return wrapped


@bp.get("/")
@login_required
def dashboard():
    with session_scope() as session:
        data = {
            "sales": list_sales(session),
            "services": list_service_requests(session),
            "complaints": list_complaints(session),
            "ratings": list_ratings(session, limit=100),
            "summary": rating_summary(session),
        }
    return render_template("admin/dashboard.html", **data)
