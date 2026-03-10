from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Meeting

router = APIRouter(prefix="/meetings", tags=["meetings"])


@router.get("/", response_model=list[Meeting])
def list_meetings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Meeting).offset(skip).limit(limit)).all()


@router.get("/{meeting_id:path}", response_model=Meeting)
def get_meeting(meeting_id: str, db: Session = Depends(get_db)):
    meeting = db.get(Meeting, meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting
