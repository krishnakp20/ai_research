from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.patient import Gender


class PatientBase(BaseModel):
    full_name: str
    date_of_birth: date | None = None
    gender: Gender | None = None
    phone: str | None = None
    email: EmailStr | None = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    full_name: str | None = None
    date_of_birth: date | None = None
    gender: Gender | None = None
    phone: str | None = None
    email: EmailStr | None = None


class PatientRead(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
