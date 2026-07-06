from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.prescription import Prescription

router = APIRouter()


@router.get("/{prescription_id}/download")
def download_prescription(prescription_id: str, db: Session = Depends(get_db)) -> FileResponse:
    prescription = db.get(Prescription, prescription_id)
    if prescription is None or not os.path.exists(prescription.pdf_path):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Prescription PDF not found")
    return FileResponse(
        prescription.pdf_path,
        media_type="application/pdf",
        filename=f"prescription-{prescription.consultation_id}.pdf",
    )
