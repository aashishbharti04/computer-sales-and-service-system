"""Business-logic layer — the only place that touches the ORM.

Both the Flask routes and the CLI go through these functions, so input
validation and SQL safety live in exactly one place.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Complaint, Rating, Sale, ServiceRequest
from .schemas import ComplaintCreate, RatingCreate, SaleCreate, ServiceRequestCreate


def create_sale(session: Session, data: SaleCreate) -> Sale:
    sale = Sale(**data.model_dump())
    session.add(sale)
    session.flush()
    return sale


def create_service_request(session: Session, data: ServiceRequestCreate) -> ServiceRequest:
    req = ServiceRequest(**data.model_dump())
    session.add(req)
    session.flush()
    return req


def create_rating(session: Session, data: RatingCreate) -> Rating:
    rating = Rating(**data.model_dump())
    session.add(rating)
    session.flush()
    return rating


def create_complaint(session: Session, data: ComplaintCreate) -> Complaint:
    complaint = Complaint(**data.model_dump())
    session.add(complaint)
    session.flush()
    return complaint


def list_ratings(session: Session, limit: int = 50) -> list[Rating]:
    stmt = select(Rating).order_by(Rating.created_at.desc()).limit(limit)
    return list(session.scalars(stmt))


def list_sales(session: Session, limit: int = 100) -> list[Sale]:
    return list(session.scalars(select(Sale).order_by(Sale.created_at.desc()).limit(limit)))


def list_service_requests(session: Session, limit: int = 100) -> list[ServiceRequest]:
    return list(
        session.scalars(
            select(ServiceRequest).order_by(ServiceRequest.created_at.desc()).limit(limit)
        )
    )


def list_complaints(session: Session, limit: int = 100) -> list[Complaint]:
    return list(
        session.scalars(select(Complaint).order_by(Complaint.created_at.desc()).limit(limit))
    )


def rating_summary(session: Session) -> dict[str, float | int]:
    ratings = list(session.scalars(select(Rating.rating)))
    if not ratings:
        return {"count": 0, "average": 0.0}
    return {"count": len(ratings), "average": round(sum(ratings) / len(ratings), 2)}


def thank_you_message(rating: int, kind: str = "sales") -> str:
    """Preserves the original tone from the school project, but on the new schema."""
    apology = "Sorry for our poor performance — we will do better next time."
    thanks = "Thanks for rating us — we will keep improving."
    return apology if rating < 5 else thanks


def init_db_for_dev() -> None:
    """Create all tables. Only for dev / tests — production uses Alembic."""
    from .db import Base, get_engine

    Base.metadata.create_all(get_engine())
