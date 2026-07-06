from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CHAR, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, str_enum

if TYPE_CHECKING:
    from app.models.doctor import Doctor
    from app.models.extraction import Extraction
    from app.models.patient import Patient
    from app.models.prescription import Prescription
    from app.models.transcript_segment import TranscriptSegment


class ConsultationStatus(str, enum.Enum):
    CREATED = "created"
    RECORDING = "recording"
    TRANSCRIBING = "transcribing"
    EXTRACTING = "extracting"
    REVIEW = "review"
    FINALIZED = "finalized"


class Consultation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "consultations"

    patient_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id: Mapped[str] = mapped_column(CHAR(36), ForeignKey("doctors.id"), nullable=False, index=True)
    status: Mapped[ConsultationStatus] = mapped_column(
        str_enum(ConsultationStatus), default=ConsultationStatus.CREATED, nullable=False
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime)

    patient: Mapped["Patient"] = relationship(back_populates="consultations")
    doctor: Mapped["Doctor"] = relationship(back_populates="consultations")
    transcript_segments: Mapped[list["TranscriptSegment"]] = relationship(
        back_populates="consultation",
        cascade="all, delete-orphan",
        order_by="TranscriptSegment.start_time",
    )
    extraction: Mapped["Extraction | None"] = relationship(
        back_populates="consultation", cascade="all, delete-orphan", uselist=False
    )
    prescription: Mapped["Prescription | None"] = relationship(
        back_populates="consultation", cascade="all, delete-orphan", uselist=False
    )
