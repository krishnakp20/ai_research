from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.consultation import ConsultationStatus
from app.schemas.extraction import ExtractionRead
from app.schemas.prescription import PrescriptionRead
from app.schemas.transcript import TranscriptSegmentRead


class ConsultationCreate(BaseModel):
    patient_id: str
    doctor_id: str


class ConsultationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    patient_id: str
    doctor_id: str
    status: ConsultationStatus
    started_at: datetime | None = None
    ended_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ConsultationDetail(ConsultationRead):
    transcript_segments: list[TranscriptSegmentRead] = []
    extraction: ExtractionRead | None = None
    prescription: PrescriptionRead | None = None
