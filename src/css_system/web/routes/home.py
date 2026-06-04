"""Landing page."""

from __future__ import annotations

from flask import Blueprint, render_template

from ...db import session_scope
from ...services import rating_summary

bp = Blueprint("home", __name__)


@bp.get("/")
def index():
    with session_scope() as session:
        summary = rating_summary(session)
    return render_template("home.html", summary=summary)
