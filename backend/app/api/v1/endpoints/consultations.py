from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import Settings, get_settings
from app.models.consultation import Consultation, ConsultationStatus
from app.models.doctor import Doctor
from app.models.extraction import Extraction
from app.models.patient import Patient
from app.models.prescription import Prescription
from app.schemas.consultation import ConsultationCreate, ConsultationDetail, ConsultationRead
from app.schemas.extraction import ExtractionRead, ExtractionUpdate
from app.schemas.prescription import PrescriptionRead
from app.services.consultation_service import ConsultationService

router = APIRouter()


def _get_consultation_or_404(db: Session, consultation_id: str) -> Consultation:
    consultation = db.get(Consultation, consultation_id)
    if consultation is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Consultation not found")
    return consultation


@router.post("", response_model=ConsultationRead, status_code=status.HTTP_201_CREATED)
def create_consultation(
    payload: ConsultationCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Consultation:
    if db.get(Patient, payload.patient_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    if db.get(Doctor, payload.doctor_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doctor not found")

    service = ConsultationService(db, settings)
    return service.create(payload.patient_id, payload.doctor_id)


@router.get("", response_model=list[ConsultationRead])
def list_consultations(db: Session = Depends(get_db)) -> list[Consultation]:
    return db.query(Consultation).order_by(Consultation.created_at.desc()).all()


@router.get("/{consultation_id}", response_model=ConsultationDetail)
def get_consultation(consultation_id: str, db: Session = Depends(get_db)) -> Consultation:
    return _get_consultation_or_404(db, consultation_id)


@router.post("/{consultation_id}/finish", response_model=ExtractionRead)
async def finish_consultation(
    consultation_id: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Extraction:
    """Stops recording (if still active) and runs OpenAI extraction. Call
    this after closing the audio WebSocket."""

    consultation = _get_consultation_or_404(db, consultation_id)
    if consultation.status not in (ConsultationStatus.RECORDING, ConsultationStatus.CREATED):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Consultation is {consultation.status.value}, cannot finish from this state",
        )

    service = ConsultationService(db, settings)
    return await service.stop_recording_and_extract(consultation)


@router.put("/{consultation_id}/extraction", response_model=ExtractionRead)
def update_consultation_extraction(
    consultation_id: str,
    payload: ExtractionUpdate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Extraction:
    """Doctor edits the AI-extracted fields before finalizing."""

    consultation = _get_consultation_or_404(db, consultation_id)
    if consultation.extraction is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No extraction to update yet")
    if consultation.status != ConsultationStatus.REVIEW:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Consultation is {consultation.status.value}, extraction is not editable",
        )

    service = ConsultationService(db, settings)
    return service.update_extraction(consultation.extraction, payload)


@router.post(
    "/{consultation_id}/finalize", response_model=PrescriptionRead, status_code=status.HTTP_201_CREATED
)
def finalize_consultation(
    consultation_id: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Prescription:
    consultation = _get_consultation_or_404(db, consultation_id)
    if consultation.status != ConsultationStatus.REVIEW:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Consultation is {consultation.status.value}, must be in review to finalize",
        )
    if consultation.extraction is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "No extraction to finalize")

    service = ConsultationService(db, settings)
    return service.finalize(consultation, consultation.patient, consultation.doctor, consultation.extraction)
