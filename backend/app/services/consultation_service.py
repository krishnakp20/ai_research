"""Orchestrates a consultation's lifecycle: state transitions, transcript
persistence, triggering LLM extraction, and finalizing with a prescription
PDF. This is the only place that mutates `Consultation.status`."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.consultation import Consultation, ConsultationStatus
from app.models.doctor import Doctor
from app.models.extraction import Extraction
from app.models.medicine import Medicine
from app.models.patient import Patient
from app.models.prescription import Prescription
from app.models.transcript_segment import Speaker, TranscriptSegment
from app.schemas.extraction import ExtractionUpdate
from app.schemas.medicine import MedicineCreate
from app.services.deepgram_service import TranscriptChunk
from app.services.openai_service import OpenAIExtractionService
from app.services.pdf_service import PrescriptionPDFService

logger = logging.getLogger(__name__)


def _medicine_from(med: MedicineCreate) -> Medicine:
    return Medicine(
        name=med.name,
        dosage=med.dosage,
        frequency=med.frequency,
        duration=med.duration,
        instructions=med.instructions,
    )


class ConsultationService:
    def __init__(
        self,
        db: Session,
        settings: Settings,
        extraction_service: OpenAIExtractionService | None = None,
        pdf_service: PrescriptionPDFService | None = None,
    ) -> None:
        self._db = db
        self._settings = settings
        # Lazy: constructing OpenAIExtractionService opens an HTTP connection
        # pool. ConsultationService is instantiated on every consultation API
        # call, most of which (list/get/finalize) never touch extraction.
        self._extraction_service = extraction_service
        self._pdf_service = pdf_service or PrescriptionPDFService(settings)

    def _get_extraction_service(self) -> OpenAIExtractionService:
        if self._extraction_service is None:
            self._extraction_service = OpenAIExtractionService(self._settings)
        return self._extraction_service

    def create(self, patient_id: str, doctor_id: str) -> Consultation:
        consultation = Consultation(patient_id=patient_id, doctor_id=doctor_id, status=ConsultationStatus.CREATED)
        self._db.add(consultation)
        self._db.commit()
        self._db.refresh(consultation)
        return consultation

    def get(self, consultation_id: str) -> Consultation | None:
        return self._db.get(Consultation, consultation_id)

    def start_recording(self, consultation: Consultation) -> None:
        consultation.status = ConsultationStatus.RECORDING
        consultation.started_at = datetime.now(timezone.utc)
        self._db.commit()

    def append_transcript_chunk(
        self, consultation: Consultation, chunk: TranscriptChunk, speaker: Speaker
    ) -> TranscriptSegment:
        segment = TranscriptSegment(
            consultation_id=consultation.id,
            speaker=speaker,
            speaker_channel=chunk.speaker_channel,
            text=chunk.text,
            is_final=chunk.is_final,
            start_time=chunk.start_time,
            end_time=chunk.end_time,
        )
        self._db.add(segment)
        self._db.commit()
        return segment

    async def stop_recording_and_extract(self, consultation: Consultation) -> Extraction:
        consultation.status = ConsultationStatus.TRANSCRIBING
        consultation.ended_at = datetime.now(timezone.utc)
        self._db.commit()

        transcript_text = self._build_transcript_text(consultation)

        consultation.status = ConsultationStatus.EXTRACTING
        self._db.commit()

        result, raw_response = await self._get_extraction_service().extract_clinical_data(transcript_text)

        extraction = Extraction(
            consultation_id=consultation.id,
            raw_llm_response=raw_response,
            medicines=[_medicine_from(med) for med in result.medicines],
            **result.model_dump(exclude={"medicines"}),
        )
        self._db.add(extraction)

        consultation.status = ConsultationStatus.REVIEW
        self._db.commit()
        self._db.refresh(extraction)
        return extraction

    def _build_transcript_text(self, consultation: Consultation) -> str:
        segments = (
            self._db.query(TranscriptSegment)
            .filter(
                TranscriptSegment.consultation_id == consultation.id,
                TranscriptSegment.is_final.is_(True),
            )
            .order_by(TranscriptSegment.start_time)
            .all()
        )
        return "\n".join(f"{segment.speaker.value.title()}: {segment.text}" for segment in segments)

    def update_extraction(self, extraction: Extraction, update: ExtractionUpdate) -> Extraction:
        for field, value in update.model_dump(exclude={"medicines"}).items():
            setattr(extraction, field, value)
        extraction.edited_by_doctor = True
        extraction.medicines = [_medicine_from(med) for med in update.medicines]
        self._db.commit()
        self._db.refresh(extraction)
        return extraction

    def finalize(
        self, consultation: Consultation, patient: Patient, doctor: Doctor, extraction: Extraction
    ) -> Prescription:
        pdf_path = self._pdf_service.generate(consultation, patient, doctor, extraction)
        prescription = Prescription(
            consultation_id=consultation.id,
            pdf_path=pdf_path,
            generated_at=datetime.now(timezone.utc),
        )
        self._db.add(prescription)
        consultation.status = ConsultationStatus.FINALIZED
        self._db.commit()
        self._db.refresh(prescription)
        return prescription
