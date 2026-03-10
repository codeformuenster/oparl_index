from datetime import datetime
from typing import Optional

from sqlmodel import Column, DateTime, Field, SQLModel


class Organization(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = Field(default="https://schema.oparl.org/1.1/Organization")
    body: str
    name: str
    short_name: Optional[str] = Field(default=None, sa_column=Column("shortName"))
    start_date: Optional[datetime] = Field(default=None, sa_column=Column("startDate", DateTime(timezone=True)))
    created: datetime = Field(sa_column=Column(DateTime(timezone=True)))
    modified: datetime = Field(sa_column=Column(DateTime(timezone=True)))
