"""Modernized interactive CLI — same five user-facing actions as the original,
but with input validation, parameterized SQL (via the services layer), a real
menu loop, and graceful handling of malformed input.
"""

from __future__ import annotations

import sys

from pydantic import ValidationError

from ..db import session_scope
from ..models import ComplaintKind
from ..schemas import ComplaintCreate, RatingCreate, SaleCreate, ServiceRequestCreate
from ..services import (
    create_complaint,
    create_rating,
    create_sale,
    create_service_request,
    init_db_for_dev,
    list_ratings,
    rating_summary,
    thank_you_message,
)

BANNER = """
======================================================
       COMPUTER SALES AND SERVICE SYSTEM (CLI)
======================================================
"""

MENU = """
1. Buy a computer part
2. Request a service
3. File a complaint
4. See ratings and comments
5. Exit
"""


def _prompt(label: str, *, allow_empty: bool = False) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value or allow_empty:
            return value
        print("  (please enter a value)")


def _prompt_int(label: str, *, low: int | None = None, high: int | None = None) -> int:
    while True:
        raw = input(f"{label}: ").strip()
        try:
            n = int(raw)
        except ValueError:
            print("  (please enter a whole number)")
            continue
        if low is not None and n < low:
            print(f"  (must be >= {low})")
            continue
        if high is not None and n > high:
            print(f"  (must be <= {high})")
            continue
        return n


def _capture_customer() -> dict[str, str]:
    return {
        "customer_name": _prompt("Your name"),
        "phone": _prompt("Phone number"),
        "email": _prompt("Email"),
        "address": _prompt("Address"),
    }


def _do_sales() -> None:
    print("\n--- COMPUTER SALES ---")
    payload = _capture_customer()
    payload["part"] = _prompt("Computer part you need")
    try:
        data = SaleCreate(**payload)
    except ValidationError as e:
        print(f"\nInvalid input:\n{e}\n")
        return
    with session_scope() as session:
        sale = create_sale(session, data)
        sale_id = sale.id
    print(f"\nThank you, {data.customer_name}! Your part will be delivered shortly (cash on delivery).")
    _do_rating(sale_id=sale_id, kind="sales", carry=data.model_dump())


def _do_service() -> None:
    print("\n--- COMPUTER SERVICE ---")
    payload = _capture_customer()
    payload["service"] = _prompt("Service you want")
    try:
        data = ServiceRequestCreate(**payload)
    except ValidationError as e:
        print(f"\nInvalid input:\n{e}\n")
        return
    with session_scope() as session:
        req = create_service_request(session, data)
        req_id = req.id
    print(f"\nThank you, {data.customer_name}! A technician will be in touch.")
    _do_rating(service_request_id=req_id, kind="service", carry=data.model_dump())


def _do_rating(
    *,
    sale_id: int | None = None,
    service_request_id: int | None = None,
    kind: str = "sales",
    carry: dict | None = None,
) -> None:
    print("\n--- RATING AND COMMENT ---")
    rating = _prompt_int("Rating (1-10)", low=1, high=10)
    comment = _prompt("Comment", allow_empty=True)
    carry = carry or {}
    try:
        data = RatingCreate(
            rating=rating,
            comment=comment,
            customer_name=carry.get("customer_name", ""),
            phone=carry.get("phone", ""),
            email=carry.get("email", ""),
            sale_id=sale_id,
            service_request_id=service_request_id,
        )
    except ValidationError as e:
        print(f"\nInvalid input:\n{e}\n")
        return
    with session_scope() as session:
        create_rating(session, data)
    print(f"\n{thank_you_message(rating, kind=kind)}")


def _do_complaint() -> None:
    print("\n--- FILE A COMPLAINT ---")
    print("  1. Problem with a sale")
    print("  2. Problem with a service")
    print("  3. Problem with a delivery / service person")
    sub = _prompt_int("Which one", low=1, high=3)
    kind = {1: ComplaintKind.sales, 2: ComplaintKind.service, 3: ComplaintKind.delivery}[sub]

    payload = {
        "kind": kind,
        "customer_name": _prompt("Your name"),
        "phone": _prompt("Phone number"),
        "staff_name": _prompt("Name of the staff member involved (or blank)", allow_empty=True),
        "description": _prompt("Describe the problem"),
    }
    try:
        data = ComplaintCreate(**payload)
    except ValidationError as e:
        print(f"\nInvalid input:\n{e}\n")
        return
    with session_scope() as session:
        create_complaint(session, data)
    print("\nSorry for the trouble — we have logged your complaint and will follow up.")


def _do_view_ratings() -> None:
    print("\n--- RATINGS AND COMMENTS ---")
    with session_scope() as session:
        ratings = list_ratings(session, limit=20)
        summary = rating_summary(session)
    if not ratings:
        print("(no ratings yet — be the first!)")
        return
    print(f"Average: {summary['average']} / 10  ·  {summary['count']} total\n")
    for r in ratings:
        ts = r.created_at.strftime("%d %b %Y %H:%M")
        author = f" — {r.customer_name}" if r.customer_name else ""
        comment = r.comment or "(no comment)"
        print(f"  [{ts}] {r.rating}/10{author}\n    {comment}\n")


def main(argv: list[str] | None = None) -> int:
    init_db_for_dev()
    print(BANNER)
    while True:
        print(MENU)
        try:
            choice = _prompt_int("Enter your choice", low=1, high=5)
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if choice == 1:
            _do_sales()
        elif choice == 2:
            _do_service()
        elif choice == 3:
            _do_complaint()
        elif choice == 4:
            _do_view_ratings()
        elif choice == 5:
            print("\nGoodbye!")
            return 0


if __name__ == "__main__":
    sys.exit(main())
