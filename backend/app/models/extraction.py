from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import CHAR, Boolean, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.consultation import Consultation
    from app.models.medicine import Medicine


class Extraction(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """OpenAI's structured read of a consultation transcript (see
    services/openai_service.py). One-to-one with Consultation.
    `raw_llm_response` is kept for audit/debugging; the typed columns are
    what the UI reads and the doctor edits.

    Vitals are rarely spoken aloud in a consultation (they're read off a BP
    cuff/thermometer), so those four columns are mostly filled in by the
    doctor on the review screen rather than extracted from the transcript."""

    __tablename__ = "extractions"

    consultation_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("consultations.id"), nullable=False, unique=True, index=True
    )

    chief_complaints: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    history_of_illness: Mapped[str | None] = mapped_column(Text)
    symptoms: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    diagnosis: Mapped[str | None] = mapped_column(Text)
    tests: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    preventive_aspects: Mapped[str | None] = mapped_column(Text)
    follow_up: Mapped[str | None] = mapped_column(Text)

    vitals_bp: Mapped[str | None] = mapped_column(String(20))
    vitals_pulse: Mapped[str | None] = mapped_column(String(20))
    vitals_temperature: Mapped[str | None] = mapped_column(String(20))
    vitals_weight: Mapped[str | None] = mapped_column(String(20))

    raw_llm_response: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    edited_by_doctor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    consultation: Mapped["Consultation"] = relationship(back_populates="extraction")
    medicines: Mapped[list["Medicine"]] = relationship(
        back_populates="extraction", cascade="all, delete-orphan"
    )
