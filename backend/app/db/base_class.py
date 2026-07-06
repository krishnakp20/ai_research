"""Declarative base + reusable column mixins shared by all models."""

import enum
import uuid
from datetime import datetime
from typing import TypeVar

from sqlalchemy import CHAR, DateTime, Enum, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

_E = TypeVar("_E", bound=enum.Enum)


class Base(DeclarativeBase):
    pass


def generate_uuid() -> str:
    return str(uuid.uuid4())


def str_enum(enum_cls: type[_E]) -> Enum:
    """SQLAlchemy's Enum type stores the Python member *name* by default
    (e.g. "CREATED"), not its *value* — surprising for a `str, Enum` member
    whose value is already the lowercase wire format. `values_callable`
    makes the DB column store `.value` instead, matching what the API
    already serializes."""

    return Enum(enum_cls, values_callable=lambda obj: [e.value for e in obj])


class UUIDPrimaryKeyMixin:
    """MySQL has no native UUID type — store as a fixed-length CHAR(36)."""

    id: Mapped[str] = mapped_column(CHAR(36), primary_key=True, default=generate_uuid)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
