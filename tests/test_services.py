"""Direct tests of the services layer — no Flask in the picture."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from css_system.db import session_scope
from css_system.models import ComplaintKind
from css_system.schemas import (
    ComplaintCreate,
    RatingCreate,
    SaleCreate,
    ServiceRequestCreate,
)
from css_system.services import (
    create_complaint,
    create_rating,
    create_sale,
    create_service_request,
    list_complaints,
    list_ratings,
    list_sales,
    list_service_requests,
    rating_summary,
    thank_you_message,
)


def test_create_sale_persists_and_returns_id():
    with session_scope() as s:
        sale = create_sale(
            s,
            SaleCreate(
                customer_name="Aashish",
                phone="+91 98765 43210",
                email="a@example.com",
                address="HSR Layout, Bangalore",
                part="16 GB DDR4 RAM",
            ),
        )
        assert sale.id is not None
    with session_scope() as s:
        rows = list_sales(s)
        assert len(rows) == 1 and rows[0].part == "16 GB DDR4 RAM"


def test_create_service_request_persists():
    with session_scope() as s:
        req = create_service_request(
            s,
            ServiceRequestCreate(
                customer_name="Asur",
                phone="9876543210",
                email="b@example.com",
                address="Coimbatore",
                service="Screen replacement",
            ),
        )
        assert req.id is not None


def test_complaint_kinds_consolidated():
    with session_scope() as s:
        for kind in (ComplaintKind.sales, ComplaintKind.service, ComplaintKind.delivery):
            create_complaint(
                s,
                ComplaintCreate(
                    kind=kind,
                    customer_name="X",
                    phone="9999999999",
                    description=f"problem with {kind.value}",
                ),
            )
    with session_scope() as s:
        rows = list_complaints(s)
        assert len(rows) == 3
        assert {r.kind for r in rows} == {
            ComplaintKind.sales,
            ComplaintKind.service,
            ComplaintKind.delivery,
        }


def test_rating_summary_handles_empty_and_populated():
    with session_scope() as s:
        assert rating_summary(s) == {"count": 0, "average": 0.0}
    with session_scope() as s:
        for n in (3, 7, 10):
            create_rating(s, RatingCreate(rating=n, comment=f"c{n}"))
    with session_scope() as s:
        summary = rating_summary(s)
        assert summary["count"] == 3
        assert summary["average"] == pytest.approx((3 + 7 + 10) / 3, rel=0, abs=0.01)
        assert len(list_ratings(s)) == 3


@pytest.mark.parametrize(
    "rating,kind,starts",
    [
        (1, "sales", "Sorry"),
        (4, "sales", "Sorry"),
        (5, "sales", "Thanks"),
        (10, "service", "Thanks"),
    ],
)
def test_thank_you_message_branches(rating, kind, starts):
    assert thank_you_message(rating, kind=kind).startswith(starts)


def test_rating_out_of_range_rejected_by_schema():
    with pytest.raises(ValidationError):
        RatingCreate(rating=0)
    with pytest.raises(ValidationError):
        RatingCreate(rating=11)


def test_sale_rejects_invalid_email_and_phone():
    with pytest.raises(ValidationError):
        SaleCreate(
            customer_name="X",
            phone="abc",  # invalid
            email="ok@example.com",
            address="A",
            part="P",
        )
    with pytest.raises(ValidationError):
        SaleCreate(
            customer_name="X",
            phone="9876543210",
            email="not-an-email",
            address="A",
            part="P",
        )


def test_sql_injection_attempt_is_stored_as_literal_string():
    """Original code used string-concat SQL — this one parameterizes everything."""
    payload = "Robert'); DROP TABLE sales;--"
    with session_scope() as s:
        sale = create_sale(
            s,
            SaleCreate(
                customer_name=payload,
                phone="9999999999",
                email="x@example.com",
                address="A",
                part="P",
            ),
        )
        sid = sale.id
    with session_scope() as s:
        rows = list_sales(s)
        assert len(rows) == 1
        assert rows[0].id == sid
        assert rows[0].customer_name == payload  # stored verbatim, not executed
        assert list_service_requests(s) == []
