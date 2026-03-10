from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import File

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/", response_model=list[File])
def list_files(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(File).offset(skip).limit(limit)).all()


@router.get("/{file_id:path}", response_model=File)
def get_file(file_id: str, db: Session = Depends(get_db)):
    file = db.get(File, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file
