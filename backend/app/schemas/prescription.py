from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PrescriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    consultation_id: str
    pdf_path: str
    generated_at: datetime
    created_at: datetime
