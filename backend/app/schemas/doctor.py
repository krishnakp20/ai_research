from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class DoctorBase(BaseModel):
    full_name: str
    email: EmailStr
    specialization: str | None = None
    registration_number: str | None = None
    phone: str | None = None


class DoctorCreate(DoctorBase):
    pass


class DoctorUpdate(BaseModel):
    full_name: str | None = None
    specialization: str | None = None
    registration_number: str | None = None
    phone: str | None = None


class DoctorRead(DoctorBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
