from datetime import datetime
from typing import Optional

from sqlalchemy import JSON
from sqlmodel import Column, DateTime, Field, SQLModel


def _or_none(val):
    """Convert empty strings/falsy values to None."""
    return val if val else None


def _parse_dt(val):
    """Parse ISO 8601 datetime string, return None if empty/missing."""
    return datetime.fromisoformat(val) if val else None


# --- Political structure ---


class Organization(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    body: str = ""
    name: str = ""
    short_name: Optional[str] = Field(default=None, sa_column=Column("shortName"))
    start_date: Optional[str] = Field(default=None, sa_column=Column("startDate"))
    end_date: Optional[str] = Field(default=None, sa_column=Column("endDate"))
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Organization":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            body=data.get("body", ""),
            name=data.get("name", ""),
            short_name=_or_none(data.get("shortName")),
            start_date=_or_none(data.get("startDate")),
            end_date=_or_none(data.get("endDate")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


# --- People ---


class Person(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    body: str = ""
    name: str = ""
    family_name: Optional[str] = Field(default=None, sa_column=Column("familyName"))
    given_name: Optional[str] = Field(default=None, sa_column=Column("givenName"))
    form_of_address: Optional[str] = Field(default=None, sa_column=Column("formOfAddress"))
    gender: Optional[str] = None
    title: Optional[list] = Field(default=None, sa_column=Column(JSON))
    phone: Optional[list] = Field(default=None, sa_column=Column(JSON))
    email: Optional[list] = Field(default=None, sa_column=Column(JSON))
    location: Optional[str] = None
    web: Optional[str] = None
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Person":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            body=data.get("body", ""),
            name=data.get("name", ""),
            family_name=_or_none(data.get("familyName")),
            given_name=_or_none(data.get("givenName")),
            form_of_address=_or_none(data.get("formOfAddress")),
            gender=_or_none(data.get("gender")),
            title=data.get("title") or None,
            phone=data.get("phone") or None,
            email=data.get("email") or None,
            location=_or_none(data.get("location")),
            web=_or_none(data.get("web")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


class Membership(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    person: str = ""
    organization: str = ""
    role: Optional[str] = None
    voting_right: Optional[bool] = Field(default=None, sa_column=Column("votingRight"))
    start_date: Optional[str] = Field(default=None, sa_column=Column("startDate"))
    end_date: Optional[str] = Field(default=None, sa_column=Column("endDate"))
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Membership":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            person=data.get("person", ""),
            organization=data.get("organization", ""),
            role=_or_none(data.get("role")),
            voting_right=data.get("votingRight"),
            start_date=_or_none(data.get("startDate")),
            end_date=_or_none(data.get("endDate")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


# --- Meetings ---


class Meeting(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    name: Optional[str] = None
    start: Optional[datetime] = Field(default=None, sa_column=Column("start", DateTime(timezone=True)))
    end: Optional[datetime] = Field(default=None, sa_column=Column("end", DateTime(timezone=True)))
    organization: Optional[list] = Field(default=None, sa_column=Column(JSON))
    invitation_id: Optional[str] = Field(default=None, sa_column=Column("invitationId"))
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Meeting":
        inv = data.get("invitation")
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            name=_or_none(data.get("name")),
            start=_parse_dt(data.get("start")),
            end=_parse_dt(data.get("end")),
            organization=data.get("organization") or None,
            invitation_id=inv["id"] if isinstance(inv, dict) else None,
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


class AgendaItem(SQLModel, table=True):
    __tablename__ = "agendaitem"

    id: str = Field(primary_key=True)
    type: str = ""
    meeting: str = ""
    number: Optional[str] = None
    item_order: Optional[int] = Field(default=None, sa_column=Column("itemOrder"))
    name: str = ""
    public: Optional[bool] = None
    consultation: Optional[str] = None
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "AgendaItem":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            meeting=data.get("meeting", ""),
            number=_or_none(data.get("number")),
            item_order=data.get("order"),
            name=data.get("name", ""),
            public=data.get("public"),
            consultation=_or_none(data.get("consultation")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


# --- Documents ---


class Paper(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    body: str = ""
    name: str = ""
    reference: Optional[str] = None
    date: Optional[str] = None
    paper_type: Optional[str] = Field(default=None, sa_column=Column("paperType"))
    main_file_id: Optional[str] = Field(default=None, sa_column=Column("mainFileId"))
    auxiliary_file_ids: Optional[list] = Field(default=None, sa_column=Column("auxiliaryFileIds", JSON))
    under_direction_of: Optional[list] = Field(default=None, sa_column=Column("underDirectionOf", JSON))
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Paper":
        main_file = data.get("mainFile")
        aux_files = data.get("auxiliaryFile") or []
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            body=data.get("body", ""),
            name=data.get("name", ""),
            reference=_or_none(data.get("reference")),
            date=_or_none(data.get("date")),
            paper_type=_or_none(data.get("paperType")),
            main_file_id=main_file["id"] if isinstance(main_file, dict) else None,
            auxiliary_file_ids=[f["id"] for f in aux_files if isinstance(f, dict)] or None,
            under_direction_of=data.get("underDirectionOf") or None,
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


class Consultation(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    paper: Optional[str] = None
    agenda_item: Optional[str] = Field(default=None, sa_column=Column("agendaItem"))
    meeting: Optional[str] = None
    organization: Optional[list] = Field(default=None, sa_column=Column(JSON))
    role: Optional[str] = None
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "Consultation":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            paper=_or_none(data.get("paper")),
            agenda_item=_or_none(data.get("agendaItem")),
            meeting=_or_none(data.get("meeting")),
            organization=data.get("organization") or None,
            role=_or_none(data.get("role")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )


class File(SQLModel, table=True):
    id: str = Field(primary_key=True)
    type: str = ""
    name: Optional[str] = None
    file_name: Optional[str] = Field(default=None, sa_column=Column("fileName"))
    mime_type: Optional[str] = Field(default=None, sa_column=Column("mimeType"))
    date: Optional[str] = None
    access_url: Optional[str] = Field(default=None, sa_column=Column("accessUrl"))
    download_url: Optional[str] = Field(default=None, sa_column=Column("downloadUrl"))
    created: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))
    modified: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True)))

    @classmethod
    def from_oparl(cls, data: dict) -> "File":
        return cls(
            id=data["id"],
            type=data.get("type", ""),
            name=_or_none(data.get("name")),
            file_name=_or_none(data.get("fileName")),
            mime_type=_or_none(data.get("mimeType")),
            date=_or_none(data.get("date")),
            access_url=_or_none(data.get("accessUrl")),
            download_url=_or_none(data.get("downloadUrl")),
            created=_parse_dt(data.get("created")),
            modified=_parse_dt(data.get("modified")),
        )
