from __future__ import annotations

import enum
from typing import TYPE_CHECKING

from sqlalchemy import CHAR, Boolean, Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, str_enum

if TYPE_CHECKING:
    from app.models.consultation import Consultation


class Speaker(str, enum.Enum):
    DOCTOR = "doctor"
    PATIENT = "patient"
    UNKNOWN = "unknown"


class TranscriptSegment(TimestampMixin, Base):
    """One finalized Deepgram transcript segment. High-volume table, so a plain
    autoincrement int PK is used instead of a UUID."""

    __tablename__ = "transcript_segments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    consultation_id: Mapped[str] = mapped_column(
        CHAR(36), ForeignKey("consultations.id"), nullable=False, index=True
    )

    speaker: Mapped[Speaker] = mapped_column(str_enum(Speaker), default=Speaker.UNKNOWN, nullable=False)
    speaker_channel: Mapped[int | None] = mapped_column(Integer)  # raw Deepgram diarization speaker id
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_final: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)  # seconds from consultation start
    end_time: Mapped[float] = mapped_column(Float, nullable=False)

    consultation: Mapped["Consultation"] = relationship(back_populates="transcript_segments")
