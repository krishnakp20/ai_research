"""Single import point that registers every model on Base.metadata before
Alembic's autogenerate (or create_all) inspects it."""

from app.db.base_class import Base  # noqa: F401
from app.models import (  # noqa: F401
    Consultation,
    Doctor,
    Extraction,
    Medicine,
    Patient,
    Prescription,
    TranscriptSegment,
)
