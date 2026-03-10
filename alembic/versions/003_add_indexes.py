"""Add indexes for web app query patterns

Revision ID: 003_add_indexes
Revises: 002_all_oparl
Create Date: 2026-03-10

"""
from typing import Sequence, Union

from alembic import op

revision: str = "003_add_indexes"
down_revision: Union[str, None] = "002_all_oparl"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Foreign-key lookups
    op.create_index("ix_membership_person", "membership", ["person"])
    op.create_index("ix_membership_organization", "membership", ["organization"])
    op.create_index("ix_agendaitem_meeting", "agendaitem", ["meeting"])
    op.create_index("ix_consultation_paper", "consultation", ["paper"])
    op.create_index("ix_consultation_meeting", "consultation", ["meeting"])

    # Filter by body
    op.create_index("ix_organization_body", "organization", ["body"])
    op.create_index("ix_person_body", "person", ["body"])
    op.create_index("ix_paper_body", "paper", ["body"])

    # Sorting by date/name
    op.create_index("ix_meeting_start", "meeting", ["start"])
    op.create_index("ix_paper_date", "paper", ["date"])
    op.create_index("ix_organization_name", "organization", ["name"])
    op.create_index("ix_person_name", "person", ["name"])

    # Recently modified
    op.create_index("ix_meeting_modified", "meeting", ["modified"])
    op.create_index("ix_paper_modified", "paper", ["modified"])
    op.create_index("ix_person_modified", "person", ["modified"])


def downgrade() -> None:
    op.drop_index("ix_person_modified", "person")
    op.drop_index("ix_paper_modified", "paper")
    op.drop_index("ix_meeting_modified", "meeting")
    op.drop_index("ix_person_name", "person")
    op.drop_index("ix_organization_name", "organization")
    op.drop_index("ix_paper_date", "paper")
    op.drop_index("ix_meeting_start", "meeting")
    op.drop_index("ix_paper_body", "paper")
    op.drop_index("ix_person_body", "person")
    op.drop_index("ix_organization_body", "organization")
    op.drop_index("ix_consultation_meeting", "consultation")
    op.drop_index("ix_consultation_paper", "consultation")
    op.drop_index("ix_agendaitem_meeting", "agendaitem")
    op.drop_index("ix_membership_organization", "membership")
    op.drop_index("ix_membership_person", "membership")
