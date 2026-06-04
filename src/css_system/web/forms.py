"""WTForms — server-side validation with CSRF protection (inherited from FlaskForm)."""

from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField, TextAreaField
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    NumberRange,
    Optional,
    Regexp,
)

PHONE_REGEX = r"^[+]?[\d\s\-()]{6,20}$"
PHONE_MESSAGE = "Use 6–20 digits. + - ( ) and spaces are allowed."


class _CustomerFieldsMixin:
    customer_name = StringField(
        "Your name", validators=[DataRequired(), Length(max=100)]
    )
    phone = StringField(
        "Phone number",
        validators=[DataRequired(), Regexp(PHONE_REGEX, message=PHONE_MESSAGE)],
    )
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(max=120)]
    )
    address = StringField(
        "Address", validators=[DataRequired(), Length(max=255)]
    )


class SaleForm(FlaskForm, _CustomerFieldsMixin):
    part = StringField(
        "Computer part you need", validators=[DataRequired(), Length(max=120)]
    )


class ServiceForm(FlaskForm, _CustomerFieldsMixin):
    service = StringField(
        "Service you want", validators=[DataRequired(), Length(max=120)]
    )


class RatingForm(FlaskForm):
    rating = IntegerField(
        "Rating (1–10)",
        validators=[DataRequired(), NumberRange(min=1, max=10)],
    )
    comment = TextAreaField(
        "Comment", validators=[Optional(), Length(max=1000)]
    )
    customer_name = StringField("Name", validators=[Optional(), Length(max=100)])
    phone = StringField("Phone", validators=[Optional(), Regexp(PHONE_REGEX, message=PHONE_MESSAGE)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=120)])


class ComplaintForm(FlaskForm):
    kind = SelectField(
        "Complaint about",
        choices=[
            ("sales", "A sale (item / part)"),
            ("service", "A service request"),
            ("delivery", "A delivery / service person"),
        ],
        validators=[DataRequired()],
    )
    customer_name = StringField("Your name", validators=[DataRequired(), Length(max=100)])
    phone = StringField(
        "Phone number",
        validators=[DataRequired(), Regexp(PHONE_REGEX, message=PHONE_MESSAGE)],
    )
    staff_name = StringField(
        "Name of the staff member involved (optional)",
        validators=[Optional(), Length(max=100)],
    )
    description = TextAreaField(
        "Describe the problem",
        validators=[DataRequired(), Length(min=5, max=1000)],
    )
