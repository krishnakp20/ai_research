from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CHAR, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.extraction import Extraction


class Medicine(TimestampMixin, Base):
    """One prescribed medicine line item, belonging to an Extraction."""

    __tablename__ = "medicines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    extraction_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey("extractions.id"), nullable=False, index=True)

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    dosage: Mapped[str | None] = mapped_column(String(100))
    frequency: Mapped[str | None] = mapped_column(String(100))
    duration: Mapped[str | None] = mapped_column(String(100))
    instructions: Mapped[str | None] = mapped_column(String(255))

    extraction: Mapped["Extraction"] = relationship(back_populates="medicines")
