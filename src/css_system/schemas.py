"""Pydantic DTOs — used at the boundary between web/CLI and the services layer.

Validation here means a TypeError or invalid email can't make it to the DB.
"""

from __future__ import annotations

import re
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, field_validator

from .models import ComplaintKind

_PHONE_RE = re.compile(r"^[+]?[\d\s\-()]{6,20}$")


def _clean_phone(value: str) -> str:
    value = value.strip()
    if not _PHONE_RE.match(value):
        raise ValueError("Phone must be 6-20 digits and may include + - ( ) spaces.")
    return value


Phone = Annotated[str, Field(min_length=6, max_length=20)]
Name = Annotated[str, Field(min_length=1, max_length=100)]
Address = Annotated[str, Field(min_length=1, max_length=255)]
ShortText = Annotated[str, Field(min_length=1, max_length=120)]


class SaleCreate(BaseModel):
    customer_name: Name
    phone: Phone
    email: EmailStr
    address: Address
    part: ShortText

    _normalize_phone = field_validator("phone")(lambda cls, v: _clean_phone(v))


class ServiceRequestCreate(BaseModel):
    customer_name: Name
    phone: Phone
    email: EmailStr
    address: Address
    service: ShortText

    _normalize_phone = field_validator("phone")(lambda cls, v: _clean_phone(v))


class RatingCreate(BaseModel):
    rating: Annotated[int, Field(ge=1, le=10)]
    comment: Annotated[str, Field(max_length=1000)] = ""
    customer_name: Annotated[str, Field(max_length=100)] = ""
    phone: Annotated[str, Field(max_length=20)] = ""
    email: Annotated[str, Field(max_length=120)] = ""
    sale_id: int | None = None
    service_request_id: int | None = None


class ComplaintCreate(BaseModel):
    kind: ComplaintKind
    customer_name: Name
    phone: Phone
    staff_name: Annotated[str, Field(max_length=100)] = ""
    description: Annotated[str, Field(min_length=1, max_length=1000)]

    _normalize_phone = field_validator("phone")(lambda cls, v: _clean_phone(v))
