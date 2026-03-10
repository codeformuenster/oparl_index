from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Consultation

router = APIRouter(prefix="/consultations", tags=["consultations"])


@router.get("/", response_model=list[Consultation])
def list_consultations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Consultation).offset(skip).limit(limit)).all()


@router.get("/{consultation_id:path}", response_model=Consultation)
def get_consultation(consultation_id: str, db: Session = Depends(get_db)):
    consultation = db.get(Consultation, consultation_id)
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return consultation
