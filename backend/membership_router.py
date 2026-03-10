from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Membership

router = APIRouter(prefix="/memberships", tags=["memberships"])


@router.get("/", response_model=list[Membership])
def list_memberships(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Membership).offset(skip).limit(limit)).all()


@router.get("/{membership_id:path}", response_model=Membership)
def get_membership(membership_id: str, db: Session = Depends(get_db)):
    membership = db.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    return membership
