"""SQLAlchemy ORM models.

Replaces the original six ad-hoc tables. Mapping from old → new:

    1_comp_sales      ->  Sale
    1_comp_service    ->  ServiceRequest
    rating_comment    ->  Rating
    sales_prob        ->  Complaint(kind="sales")
    servive_prob      ->  Complaint(kind="service")     # typo in original schema
    sb_prob           ->  Complaint(kind="delivery")    # "sales/service boy"

All three original complaint tables are consolidated into one with a `kind`
discriminator, because they had identical shape.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class ComplaintKind(StrEnum):
    sales = "sales"
    service = "service"
    delivery = "delivery"


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )


class Sale(Base, TimestampMixin):
    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    part: Mapped[str] = mapped_column(String(120), nullable=False)

    ratings: Mapped[list[Rating]] = relationship(
        back_populates="sale", cascade="all, delete-orphan"
    )


class ServiceRequest(Base, TimestampMixin):
    __tablename__ = "service_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    service: Mapped[str] = mapped_column(String(120), nullable=False)

    ratings: Mapped[list[Rating]] = relationship(
        back_populates="service_request", cascade="all, delete-orphan"
    )


class Rating(Base, TimestampMixin):
    __tablename__ = "ratings"
    __table_args__ = (CheckConstraint("rating BETWEEN 1 AND 10", name="ck_rating_range"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False, default="")
    customer_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    phone: Mapped[str] = mapped_column(String(20), nullable=False, default="")
    email: Mapped[str] = mapped_column(String(120), nullable=False, default="")

    sale_id: Mapped[int | None] = mapped_column(ForeignKey("sales.id", ondelete="SET NULL"))
    service_request_id: Mapped[int | None] = mapped_column(
        ForeignKey("service_requests.id", ondelete="SET NULL")
    )

    sale: Mapped[Sale | None] = relationship(back_populates="ratings")
    service_request: Mapped[ServiceRequest | None] = relationship(back_populates="ratings")


class Complaint(Base, TimestampMixin):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kind: Mapped[ComplaintKind] = mapped_column(String(16), nullable=False, index=True)
    customer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    staff_name: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    description: Mapped[str] = mapped_column(Text, nullable=False)
