from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.medicine import MedicineCreate, MedicineRead


class VitalsBase(BaseModel):
    """Rarely spoken aloud in a consultation (read off a BP cuff/thermometer),
    so these are mostly filled in by the doctor on the review screen rather
    than extracted from the transcript."""

    vitals_bp: str | None = None
    vitals_pulse: str | None = None
    vitals_temperature: str | None = None
    vitals_weight: str | None = None


class ExtractionBase(VitalsBase):
    chief_complaints: list[str] = []
    history_of_illness: str | None = None
    symptoms: list[str] = []
    diagnosis: str | None = None
    tests: list[str] = []
    preventive_aspects: str | None = None
    follow_up: str | None = None


class ExtractionResult(ExtractionBase):
    """Shape OpenAI's structured extraction response must match — validated
    before persisting. See services/openai_service.py."""

    medicines: list[MedicineCreate] = []


class ExtractionUpdate(ExtractionBase):
    """Doctor-edited extraction, submitted from the review screen before finalizing."""

    medicines: list[MedicineCreate] = []


class ExtractionRead(ExtractionBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    consultation_id: str
    edited_by_doctor: bool
    medicines: list[MedicineRead] = []
    created_at: datetime
    updated_at: datetime
