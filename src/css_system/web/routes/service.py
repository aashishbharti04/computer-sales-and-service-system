"""Computer-service flow — preserves the original 'choice 2' behavior."""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, url_for

from ...db import session_scope
from ...schemas import RatingCreate, ServiceRequestCreate
from ...services import create_rating, create_service_request, thank_you_message
from ..forms import RatingForm, ServiceForm

bp = Blueprint("service", __name__)


@bp.route("/", methods=["GET", "POST"])
def request_service():
    form = ServiceForm()
    if form.validate_on_submit():
        with session_scope() as session:
            req = create_service_request(
                session,
                ServiceRequestCreate(
                    customer_name=form.customer_name.data,
                    phone=form.phone.data,
                    email=form.email.data,
                    address=form.address.data,
                    service=form.service.data,
                ),
            )
            req_id = req.id
        flash(
            f"Thank you, {form.customer_name.data}! A technician will be in touch shortly.",
            "success",
        )
        return redirect(url_for("service.rate", request_id=req_id))
    return render_template("service/request.html", form=form)


@bp.route("/<int:request_id>/rate", methods=["GET", "POST"])
def rate(request_id: int):
    form = RatingForm()
    if form.validate_on_submit():
        with session_scope() as session:
            create_rating(
                session,
                RatingCreate(
                    rating=form.rating.data,
                    comment=form.comment.data or "",
                    customer_name=form.customer_name.data or "",
                    phone=form.phone.data or "",
                    email=form.email.data or "",
                    service_request_id=request_id,
                ),
            )
        flash(thank_you_message(form.rating.data, kind="service"), "info")
        return redirect(url_for("home.index"))
    return render_template("service/rate.html", form=form, request_id=request_id)
