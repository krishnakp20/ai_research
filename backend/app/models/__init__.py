from app.models.consultation import Consultation, ConsultationStatus
from app.models.doctor import Doctor
from app.models.extraction import Extraction
from app.models.medicine import Medicine
from app.models.patient import Gender, Patient
from app.models.prescription import Prescription
from app.models.transcript_segment import Speaker, TranscriptSegment

__all__ = [
    "Consultation",
    "ConsultationStatus",
    "Doctor",
    "Extraction",
    "Medicine",
    "Gender",
    "Patient",
    "Prescription",
    "Speaker",
    "TranscriptSegment",
]
