from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MedicineBase(BaseModel):
    name: str
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    instructions: str | None = None


class MedicineCreate(MedicineBase):
    pass


class MedicineRead(MedicineBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
