from app.schemas.consultation import ConsultationCreate, ConsultationDetail, ConsultationRead
from app.schemas.doctor import DoctorCreate, DoctorRead, DoctorUpdate
from app.schemas.extraction import ExtractionRead, ExtractionResult, ExtractionUpdate
from app.schemas.medicine import MedicineCreate, MedicineRead
from app.schemas.patient import PatientCreate, PatientRead, PatientUpdate
from app.schemas.prescription import PrescriptionRead
from app.schemas.transcript import TranscriptEvent, TranscriptSegmentRead

__all__ = [
    "ConsultationCreate",
    "ConsultationDetail",
    "ConsultationRead",
    "DoctorCreate",
    "DoctorRead",
    "DoctorUpdate",
    "ExtractionRead",
    "ExtractionResult",
    "ExtractionUpdate",
    "MedicineCreate",
    "MedicineRead",
    "PatientCreate",
    "PatientRead",
    "PatientUpdate",
    "PrescriptionRead",
    "TranscriptEvent",
    "TranscriptSegmentRead",
]
