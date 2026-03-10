"""Add all OParl entity tables

Revision ID: 002_all_oparl
Revises: 123456789abc
Create Date: 2026-03-10

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002_all_oparl"
down_revision: Union[str, None] = "123456789abc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Alter existing organization table ---
    op.alter_column(
        "organization", "startDate",
        type_=sa.String(),
        existing_type=sa.DateTime(timezone=True),
        existing_nullable=True,
        postgresql_using="\"startDate\"::text",
    )
    op.add_column("organization", sa.Column("endDate", sa.String(), nullable=True))

    # --- Person ---
    op.create_table(
        "person",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("body", sa.String(), nullable=False, server_default=""),
        sa.Column("name", sa.String(), nullable=False, server_default=""),
        sa.Column("familyName", sa.String(), nullable=True),
        sa.Column("givenName", sa.String(), nullable=True),
        sa.Column("formOfAddress", sa.String(), nullable=True),
        sa.Column("gender", sa.String(), nullable=True),
        sa.Column("title", sa.JSON(), nullable=True),
        sa.Column("phone", sa.JSON(), nullable=True),
        sa.Column("email", sa.JSON(), nullable=True),
        sa.Column("location", sa.String(), nullable=True),
        sa.Column("web", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- Membership ---
    op.create_table(
        "membership",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("person", sa.String(), nullable=False, server_default=""),
        sa.Column("organization", sa.String(), nullable=False, server_default=""),
        sa.Column("role", sa.String(), nullable=True),
        sa.Column("votingRight", sa.Boolean(), nullable=True),
        sa.Column("startDate", sa.String(), nullable=True),
        sa.Column("endDate", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- Meeting ---
    op.create_table(
        "meeting",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("organization", sa.JSON(), nullable=True),
        sa.Column("invitationId", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- AgendaItem ---
    op.create_table(
        "agendaitem",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("meeting", sa.String(), nullable=False, server_default=""),
        sa.Column("number", sa.String(), nullable=True),
        sa.Column("itemOrder", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(), nullable=False, server_default=""),
        sa.Column("public", sa.Boolean(), nullable=True),
        sa.Column("consultation", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- Paper ---
    op.create_table(
        "paper",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("body", sa.String(), nullable=False, server_default=""),
        sa.Column("name", sa.String(), nullable=False, server_default=""),
        sa.Column("reference", sa.String(), nullable=True),
        sa.Column("date", sa.String(), nullable=True),
        sa.Column("paperType", sa.String(), nullable=True),
        sa.Column("mainFileId", sa.String(), nullable=True),
        sa.Column("auxiliaryFileIds", sa.JSON(), nullable=True),
        sa.Column("underDirectionOf", sa.JSON(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- Consultation ---
    op.create_table(
        "consultation",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("paper", sa.String(), nullable=True),
        sa.Column("agendaItem", sa.String(), nullable=True),
        sa.Column("meeting", sa.String(), nullable=True),
        sa.Column("organization", sa.JSON(), nullable=True),
        sa.Column("role", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )

    # --- File ---
    op.create_table(
        "file",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("type", sa.String(), nullable=False, server_default=""),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("fileName", sa.String(), nullable=True),
        sa.Column("mimeType", sa.String(), nullable=True),
        sa.Column("date", sa.String(), nullable=True),
        sa.Column("accessUrl", sa.String(), nullable=True),
        sa.Column("downloadUrl", sa.String(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("modified", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("file")
    op.drop_table("consultation")
    op.drop_table("paper")
    op.drop_table("agendaitem")
    op.drop_table("meeting")
    op.drop_table("membership")
    op.drop_table("person")

    op.drop_column("organization", "endDate")
    op.alter_column(
        "organization", "startDate",
        type_=sa.DateTime(timezone=True),
        existing_type=sa.String(),
        existing_nullable=True,
        postgresql_using="\"startDate\"::timestamptz",
    )
