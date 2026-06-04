"""End-to-end-ish tests of the Flask routes."""

from __future__ import annotations

from base64 import b64encode


def test_home_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Computer Sales and Service System" in resp.data


def test_buy_flow_creates_sale_then_redirects_to_rate(client):
    resp = client.post(
        "/sales/",
        data={
            "customer_name": "Aashish",
            "phone": "+91 98765 43210",
            "email": "a@example.com",
            "address": "HSR Layout, Bangalore",
            "part": "1TB NVMe SSD",
        },
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/sales/" in resp.headers["Location"] and "/rate" in resp.headers["Location"]


def test_service_flow_creates_request(client):
    resp = client.post(
        "/service/",
        data={
            "customer_name": "Asur",
            "phone": "9876543210",
            "email": "b@example.com",
            "address": "Chennai",
            "service": "Screen replacement",
        },
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/rate" in resp.headers["Location"]


def test_complaint_route_accepts_all_kinds(client):
    for kind in ("sales", "service", "delivery"):
        resp = client.post(
            "/complaints/",
            data={
                "kind": kind,
                "customer_name": "X",
                "phone": "9999999999",
                "staff_name": "",
                "description": f"problem with {kind}",
            },
            follow_redirects=False,
        )
        assert resp.status_code == 302


def test_ratings_index_empty_state(client):
    resp = client.get("/ratings/")
    assert resp.status_code == 200
    assert b"No ratings yet" in resp.data


def test_ratings_htmx_partial(client):
    # Trigger the rating-creation flow via the services layer for setup.
    from css_system.db import session_scope
    from css_system.schemas import RatingCreate
    from css_system.services import create_rating

    with session_scope() as s:
        create_rating(s, RatingCreate(rating=9, comment="Great!", customer_name="X"))

    full = client.get("/ratings/")
    partial = client.get("/ratings/", headers={"HX-Request": "true"})
    assert full.status_code == 200 and partial.status_code == 200
    # Partial response should NOT include the full <html> shell.
    assert b"<html" in full.data
    assert b"<html" not in partial.data
    assert b"Great!" in partial.data


def test_admin_requires_auth(client):
    resp = client.get("/admin/")
    assert resp.status_code == 401
    assert "WWW-Authenticate" in resp.headers


def test_admin_with_correct_credentials(client):
    creds = b64encode(b"admin:admin").decode()
    resp = client.get("/admin/", headers={"Authorization": f"Basic {creds}"})
    assert resp.status_code == 200
    assert b"Dashboard" in resp.data


def test_404_handler_renders_branded_page(client):
    resp = client.get("/this-does-not-exist")
    assert resp.status_code == 404
    assert b"Page not found" in resp.data


def test_form_validation_rejects_bad_email(client):
    resp = client.post(
        "/sales/",
        data={
            "customer_name": "X",
            "phone": "9876543210",
            "email": "not-an-email",
            "address": "A",
            "part": "P",
        },
    )
    # Form re-renders (no redirect to /rate) because validation failed.
    assert resp.status_code == 200
    # No Sale row should have been created.
    from css_system.db import session_scope
    from css_system.services import list_sales

    with session_scope() as s:
        assert list_sales(s) == []
