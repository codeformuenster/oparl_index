from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from models import Organization
from database import get_db

router = APIRouter(prefix="/organizations", tags=["organizations"])

@router.post("/", response_model=Organization)
def create_organization(organization: Organization, db: Session = Depends(get_db)):
    """Create a new organization"""
    db.add(organization)
    db.commit()
    db.refresh(organization)
    return organization

@router.get("/", response_model=List[Organization])
def read_organizations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Read all organizations with pagination"""
    organizations = db.exec(select(Organization).offset(skip).limit(limit)).all()
    return organizations

@router.get("/{organization_id}", response_model=Organization)
def read_organization(organization_id: str, db: Session = Depends(get_db)):
    """Read a specific organization by ID"""
    organization = db.get(Organization, organization_id)
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization

@router.put("/{organization_id}", response_model=Organization)
def update_organization(
    organization_id: str, organization: Organization, db: Session = Depends(get_db)
):
    """Update an existing organization"""
    db_organization = db.get(Organization, organization_id)
    if not db_organization:
        raise HTTPException(status_code=404, detail="Organization not found")

    organization_data = organization.dict(exclude_unset=True)
    for key, value in organization_data.items():
        setattr(db_organization, key, value)

    db.add(db_organization)
    db.commit()
    db.refresh(db_organization)
    return db_organization

@router.delete("/{organization_id}")
def delete_organization(organization_id: str, db: Session = Depends(get_db)):
    """Delete an organization"""
    organization = db.get(Organization, organization_id)
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")

    db.delete(organization)
    db.commit()
    return {"ok": True}