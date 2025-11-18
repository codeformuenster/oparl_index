from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, Column, String, DateTime

class Organization(SQLModel, table=True):
    """Organization model representing an organization in the OParl system"""
    id: str = Field(primary_key=True, index=True, unique=True)
    type: str = Field(default="https://schema.oparl.org/1.1/Organization")
    body: str
    name: str
    short_name: Optional[str] = Field(default=None, sa_column=Column("shortName"))
    start_date: Optional[datetime] = Field(default=None, sa_column=Column("startDate", DateTime(timezone=True)))
    created: datetime = Field(sa_column=Column(DateTime(timezone=True)))
    modified: datetime = Field(sa_column=Column(DateTime(timezone=True)))