"""Computer-sales flow — preserves the original 'choice 1' behavior end-to-end."""

from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, url_for

from ...db import session_scope
from ...schemas import RatingCreate, SaleCreate
from ...services import create_rating, create_sale, thank_you_message
from ..forms import RatingForm, SaleForm

bp = Blueprint("sales", __name__)


@bp.route("/", methods=["GET", "POST"])
def buy():
    form = SaleForm()
    if form.validate_on_submit():
        with session_scope() as session:
            sale = create_sale(
                session,
                SaleCreate(
                    customer_name=form.customer_name.data,
                    phone=form.phone.data,
                    email=form.email.data,
                    address=form.address.data,
                    part=form.part.data,
                ),
            )
            sale_id = sale.id
        flash(f"Thank you, {form.customer_name.data}! Your part request was received.", "success")
        return redirect(url_for("sales.rate", sale_id=sale_id))
    return render_template("sales/buy.html", form=form)


@bp.route("/<int:sale_id>/rate", methods=["GET", "POST"])
def rate(sale_id: int):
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
                    sale_id=sale_id,
                ),
            )
        flash(thank_you_message(form.rating.data, kind="sales"), "info")
        return redirect(url_for("home.index"))
    return render_template("sales/rate.html", form=form, sale_id=sale_id)
