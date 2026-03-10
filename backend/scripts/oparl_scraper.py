#!/usr/bin/env python3
"""
Scrape an OParl API (System -> Bodies -> all entity types) into the database.

Usage:
    uv run python -m backend.scripts.oparl_scraper https://oparl.stadt-muenster.de/system
    uv run python -m backend.scripts.oparl_scraper https://oparl.stadt-muenster.de/system --since 2026-01-01
"""

import argparse
import logging
from datetime import datetime, timezone

import requests
from sqlmodel import Session

from backend.database import get_db
from backend.models import (
    AgendaItem,
    Consultation,
    File,
    Meeting,
    Membership,
    Organization,
    Paper,
    Person,
    _parse_dt,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def fetch_json(url: str) -> dict | None:
    """GET a single URL, return parsed JSON or None on failure."""
    try:
        resp = requests.get(url, headers={"Accept": "application/json"}, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        logger.error("Failed to fetch %s: %s", url, e)
        return None


def fetch_paginated(url: str, since: datetime | None = None) -> list[dict]:
    """
    Fetch all pages from a paginated OParl list endpoint.

    Items are assumed newest-first. If `since` is given, stops pagination
    once it hits items with `created` older than the cutoff.
    """
    items = []
    while url:
        resp = fetch_json(url)
        if not resp or "data" not in resp:
            break

        for item in resp["data"]:
            if since:
                created = _parse_dt(item.get("created"))
                if created and created < since:
                    logger.info("Hit cutoff date, stopping pagination")
                    return items
            items.append(item)

        url = resp.get("links", {}).get("next")

    return items


def scrape(system_url: str, since: datetime | None = None):
    """Scrape all entity types from an OParl system endpoint."""
    logger.info("Scraping %s%s", system_url, f" (since {since.date()})" if since else "")

    system = fetch_json(system_url)
    if not system:
        return

    bodies_resp = fetch_json(system["body"])
    if not bodies_resp or "data" not in bodies_resp:
        logger.error("Failed to fetch bodies from %s", system["body"])
        return

    db = next(get_db())
    try:
        for body in bodies_resp["data"]:
            logger.info("Scraping body: %s", body.get("name"))
            _scrape_body(db, body, since)
    finally:
        db.close()


def _scrape_body(db: Session, body: dict, since: datetime | None):
    # Organizations
    if url := body.get("organization"):
        items = fetch_paginated(url, since)
        for raw in items:
            db.merge(Organization.from_oparl(raw))
        db.commit()
        logger.info("Upserted %d organizations", len(items))

    # People + embedded Memberships
    if url := body.get("person"):
        items = fetch_paginated(url, since)
        membership_count = 0
        for raw in items:
            for m in raw.get("membership") or []:
                if isinstance(m, dict) and m.get("id"):
                    db.merge(Membership.from_oparl(m))
                    membership_count += 1
            db.merge(Person.from_oparl(raw))
        db.commit()
        logger.info("Upserted %d people, %d memberships", len(items), membership_count)

    # Meetings + embedded AgendaItems + invitation Files
    if url := body.get("meeting"):
        items = fetch_paginated(url, since)
        agenda_count = 0
        file_count = 0
        for raw in items:
            inv = raw.get("invitation")
            if isinstance(inv, dict) and inv.get("id"):
                db.merge(File.from_oparl(inv))
                file_count += 1
            for ai in raw.get("agendaItem") or []:
                if isinstance(ai, dict) and ai.get("id"):
                    db.merge(AgendaItem.from_oparl(ai))
                    agenda_count += 1
            db.merge(Meeting.from_oparl(raw))
        db.commit()
        logger.info("Upserted %d meetings, %d agenda items, %d files", len(items), agenda_count, file_count)

    # Papers + embedded Consultations + Files
    if url := body.get("paper"):
        items = fetch_paginated(url, since)
        consultation_count = 0
        file_count = 0
        for raw in items:
            mf = raw.get("mainFile")
            if isinstance(mf, dict) and mf.get("id"):
                db.merge(File.from_oparl(mf))
                file_count += 1
            for af in raw.get("auxiliaryFile") or []:
                if isinstance(af, dict) and af.get("id"):
                    db.merge(File.from_oparl(af))
                    file_count += 1
            for c in raw.get("consultation") or []:
                if isinstance(c, dict) and c.get("id"):
                    db.merge(Consultation.from_oparl(c))
                    consultation_count += 1
            db.merge(Paper.from_oparl(raw))
        db.commit()
        logger.info("Upserted %d papers, %d consultations, %d files", len(items), consultation_count, file_count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape OParl API into database")
    parser.add_argument("url", help="OParl system URL")
    parser.add_argument("--since", help="Only fetch items created after this date (YYYY-MM-DD)")
    args = parser.parse_args()

    since_dt = None
    if args.since:
        since_dt = datetime.fromisoformat(args.since)
        if since_dt.tzinfo is None:
            since_dt = since_dt.replace(tzinfo=timezone.utc)

    scrape(args.url, since_dt)
