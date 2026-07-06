from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate, DoctorRead, DoctorUpdate

router = APIRouter()


@router.post("", response_model=DoctorRead, status_code=status.HTTP_201_CREATED)
def create_doctor(payload: DoctorCreate, db: Session = Depends(get_db)) -> Doctor:
    doctor = Doctor(**payload.model_dump())
    db.add(doctor)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "A doctor with this email already exists") from exc
    db.refresh(doctor)
    return doctor


@router.get("", response_model=list[DoctorRead])
def list_doctors(db: Session = Depends(get_db)) -> list[Doctor]:
    return db.query(Doctor).order_by(Doctor.created_at.desc()).all()


@router.get("/{doctor_id}", response_model=DoctorRead)
def get_doctor(doctor_id: str, db: Session = Depends(get_db)) -> Doctor:
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doctor not found")
    return doctor


@router.patch("/{doctor_id}", response_model=DoctorRead)
def update_doctor(doctor_id: str, payload: DoctorUpdate, db: Session = Depends(get_db)) -> Doctor:
    doctor = db.get(Doctor, doctor_id)
    if doctor is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doctor not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(doctor, field, value)
    db.commit()
    db.refresh(doctor)
    return doctor
