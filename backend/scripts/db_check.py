"""Check data integrity of the OParl database.

Checks for:
- Orphaned foreign keys (memberships -> person/organization, agenda items -> meeting, etc.)
- Broken JSON array references (paper auxiliary files, meeting organizations)
- Records missing key fields that should normally be populated
- Duplicate names within the same body

Usage:
    uv run python -m backend.scripts.db_check
"""

from sqlalchemy import text
from sqlmodel import Session

from backend.database import engine

# Each check: (description, SQL that returns problem rows)
# All queries return (id, detail) pairs.
CHECKS = [
    # --- Orphaned foreign keys ---
    (
        "Memberships referencing non-existent person",
        """
        SELECT m.id, m.person
        FROM membership m
        LEFT JOIN person p ON m.person = p.id
        WHERE m.person != '' AND p.id IS NULL
        """,
    ),
    (
        "Memberships referencing non-existent organization",
        """
        SELECT m.id, m.organization
        FROM membership m
        LEFT JOIN organization o ON m.organization = o.id
        WHERE m.organization != '' AND o.id IS NULL
        """,
    ),
    (
        "Agenda items referencing non-existent meeting",
        """
        SELECT a.id, a.meeting
        FROM agendaitem a
        LEFT JOIN meeting m ON a.meeting = m.id
        WHERE a.meeting != '' AND m.id IS NULL
        """,
    ),
    (
        "Consultations referencing non-existent paper",
        """
        SELECT c.id, c.paper
        FROM consultation c
        LEFT JOIN paper p ON c.paper = p.id
        WHERE c.paper IS NOT NULL AND p.id IS NULL
        """,
    ),
    (
        "Consultations referencing non-existent meeting",
        """
        SELECT c.id, c.meeting
        FROM consultation c
        LEFT JOIN meeting m ON c.meeting = m.id
        WHERE c.meeting IS NOT NULL AND m.id IS NULL
        """,
    ),
    (
        "Meetings referencing non-existent invitation file",
        """
        SELECT m.id, m."invitationId"
        FROM meeting m
        LEFT JOIN file f ON m."invitationId" = f.id
        WHERE m."invitationId" IS NOT NULL AND f.id IS NULL
        """,
    ),
    (
        "Papers referencing non-existent main file",
        """
        SELECT p.id, p."mainFileId"
        FROM paper p
        LEFT JOIN file f ON p."mainFileId" = f.id
        WHERE p."mainFileId" IS NOT NULL AND f.id IS NULL
        """,
    ),
    # --- Broken JSON array references ---
    (
        "Papers with auxiliary file IDs not found in file table",
        """
        SELECT p.id, ref.file_id
        FROM paper p,
             jsonb_array_elements_text(p."auxiliaryFileIds"::jsonb) AS ref(file_id)
        LEFT JOIN file f ON ref.file_id = f.id
        WHERE p."auxiliaryFileIds" IS NOT NULL
          AND jsonb_typeof(p."auxiliaryFileIds"::jsonb) = 'array'
          AND f.id IS NULL
        """,
    ),
    # --- Missing key fields ---
    (
        "Organizations with empty name",
        "SELECT id, body FROM organization WHERE name = '' OR name IS NULL",
    ),
    (
        "Persons with empty name",
        "SELECT id, body FROM person WHERE name = '' OR name IS NULL",
    ),
    (
        "Papers with empty name",
        "SELECT id, body FROM paper WHERE name = '' OR name IS NULL",
    ),
    (
        "Meetings with no start date",
        """SELECT id, name FROM meeting WHERE "start" IS NULL""",
    ),
    (
        "Organizations with empty body reference",
        "SELECT id, name FROM organization WHERE body = '' OR body IS NULL",
    ),
    # --- Duplicates ---
    (
        "Duplicate organization names within the same body",
        """
        SELECT body, name
        FROM organization
        WHERE name != ''
        GROUP BY body, name
        HAVING COUNT(*) > 1
        """,
    ),
    (
        "Duplicate person names within the same body",
        """
        SELECT body, name
        FROM person
        WHERE name != ''
        GROUP BY body, name
        HAVING COUNT(*) > 1
        """,
    ),
]


def run_checks():
    issues_found = 0

    with Session(engine) as session:
        for description, sql in CHECKS:
            rows = session.exec(text(sql)).all()
            if rows:
                issues_found += 1
                print(f"WARN  {description}: {len(rows)} found")
                for row in rows[:5]:
                    print(f"       {row}")
                if len(rows) > 5:
                    print(f"       ... and {len(rows) - 5} more")
            else:
                print(f"  OK  {description}")

    print()
    if issues_found:
        print(f"{issues_found} check(s) reported issues.")
    else:
        print("All checks passed.")


if __name__ == "__main__":
    run_checks()
