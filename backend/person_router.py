from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Person

router = APIRouter(prefix="/persons", tags=["persons"])


@router.get("/", response_model=list[Person])
def list_persons(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Person).offset(skip).limit(limit)).all()


@router.get("/{person_id:path}", response_model=Person)
def get_person(person_id: str, db: Session = Depends(get_db)):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person
