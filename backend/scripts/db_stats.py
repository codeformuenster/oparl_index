"""Print statistics about the current state of the OParl database."""

from sqlalchemy import func
from sqlmodel import Session, select

from backend.database import engine
from backend.models import (
    AgendaItem,
    Consultation,
    File,
    Meeting,
    Membership,
    Organization,
    Paper,
    Person,
)

MODELS = [
    Organization,
    Person,
    Membership,
    Meeting,
    AgendaItem,
    Paper,
    Consultation,
    File,
]


def print_stats():
    with Session(engine) as session:
        print(f"{'Table':<16} {'Count':>7}   {'Oldest created':<26} {'Newest created':<26}")
        print("-" * 80)

        total = 0
        for model in MODELS:
            count = session.exec(select(func.count()).select_from(model)).one()
            oldest = session.exec(select(func.min(model.created))).one()
            newest = session.exec(select(func.max(model.created))).one()

            oldest_str = str(oldest) if oldest else "-"
            newest_str = str(newest) if newest else "-"

            print(f"{model.__tablename__:<16} {count:>7}   {oldest_str:<26} {newest_str:<26}")
            total += count

        print("-" * 80)
        print(f"{'TOTAL':<16} {total:>7}")


if __name__ == "__main__":
    print_stats()
