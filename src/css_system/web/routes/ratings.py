"""Public ratings list — replaces the original 'choice 4'."""

from __future__ import annotations

from flask import Blueprint, render_template, request

from ...db import session_scope
from ...services import list_ratings, rating_summary

bp = Blueprint("ratings", __name__)


@bp.get("/")
def index():
    with session_scope() as session:
        ratings = list_ratings(session, limit=50)
        summary = rating_summary(session)
    template = (
        "ratings/_list.html"
        if request.headers.get("HX-Request")
        else "ratings/index.html"
    )
    return render_template(template, ratings=ratings, summary=summary)
