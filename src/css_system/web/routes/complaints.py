"""Complaint flow — consolidates the three original 'choice 3' sub-tables."""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, url_for

from ...db import session_scope
from ...models import ComplaintKind
from ...schemas import ComplaintCreate
from ...services import create_complaint
from ..forms import ComplaintForm

bp = Blueprint("complaints", __name__)


@bp.route("/", methods=["GET", "POST"])
def submit():
    form = ComplaintForm()
    if form.validate_on_submit():
        with session_scope() as session:
            create_complaint(
                session,
                ComplaintCreate(
                    kind=ComplaintKind(form.kind.data),
                    customer_name=form.customer_name.data,
                    phone=form.phone.data,
                    staff_name=form.staff_name.data or "",
                    description=form.description.data,
                ),
            )
        flash(
            "Sorry for the trouble — we have logged your complaint and will follow up.",
            "success",
        )
        return redirect(url_for("home.index"))
    return render_template("complaints/submit.html", form=form)
