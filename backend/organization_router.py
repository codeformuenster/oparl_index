from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_db
from backend.models import Organization

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/", response_model=list[Organization])
def list_organizations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.exec(select(Organization).offset(skip).limit(limit)).all()


@router.get("/{organization_id:path}", response_model=Organization)
def get_organization(organization_id: str, db: Session = Depends(get_db)):
    organization = db.get(Organization, organization_id)
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization
