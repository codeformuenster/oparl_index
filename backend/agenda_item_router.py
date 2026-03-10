from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import AgendaItem

router = APIRouter(prefix="/agenda-items", tags=["agenda items"])


@router.get("/", response_model=list[AgendaItem])
def list_agenda_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(AgendaItem).offset(skip).limit(limit)).all()


@router.get("/{agenda_item_id:path}", response_model=AgendaItem)
def get_agenda_item(agenda_item_id: str, db: Session = Depends(get_db)):
    agenda_item = db.get(AgendaItem, agenda_item_id)
    if not agenda_item:
        raise HTTPException(status_code=404, detail="AgendaItem not found")
    return agenda_item
