from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Paper

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("/", response_model=list[Paper])
def list_papers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Paper).offset(skip).limit(limit)).all()


@router.get("/{paper_id:path}", response_model=Paper)
def get_paper(paper_id: str, db: Session = Depends(get_db)):
    paper = db.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper
