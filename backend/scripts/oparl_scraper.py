#!/usr/bin/env python3
"""
OPARL Scraper Script

This script fetches organizations from an OPARL API endpoint and adds them to the database
if they don't already exist. It can handle:
- Direct organization lists
- System endpoints (follows body link)
- Body endpoints (follows organization links)
"""

import requests
import logging
import sys
from pathlib import Path
from typing import List, Dict, Optional, Union
from datetime import datetime
from urllib.parse import urljoin
from sqlmodel import Session

# Add project root to Python path
sys.path.append(str(Path(__file__).parent.parent.parent))

from backend.models import Organization
from backend.database import get_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def fetch_oparl_data(url: str) -> Optional[Union[Dict, List]]:
    """
    Fetch data from an OPARL API endpoint, handling pagination if present

    Args:
        url: The URL of the OPARL API endpoint

    Returns:
        Dictionary or List containing the OPARL data (with all pages aggregated) or None if request fails
    """
    try:
        logger.info(f"Fetching data from {url}")
        response = requests.get(url, headers={'Accept': 'application/json'})
        response.raise_for_status()
        data = response.json()

        # Handle pagination if present
        if isinstance(data, dict) and "links" in data and "next" in data["links"]:
            logger.info(f"Pagination detected, fetching all pages from {url}")
            all_data = _fetch_all_paginated_data(data, url)
            return all_data

        return data
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching data from {url}: {e}")
        return None

def _fetch_all_paginated_data(initial_data: Dict, base_url: str) -> Dict:
    """
    Recursively fetch all paginated data from an OPARL API endpoint

    Args:
        initial_data: The initial data response containing pagination info
        base_url: The base URL for resolving relative URLs

    Returns:
        Dictionary containing all aggregated data from all pages
    """
    all_data = initial_data.copy()
    current_data = initial_data
    page_count = 1

    while "links" in current_data and "next" in current_data["links"]:
        next_url = current_data["links"]["next"]

        # Resolve relative URL if needed
        if not next_url.startswith('http'):
            next_url = urljoin(base_url, next_url)

        logger.info(f"Fetching page {page_count + 1} from {next_url}")
        response = requests.get(next_url, headers={'Accept': 'application/json'})
        response.raise_for_status()
        current_data = response.json()

        # Aggregate data from the next page
        if "data" in current_data and isinstance(current_data["data"], list):
            all_data["data"].extend(current_data["data"])

        # Update pagination info to reflect the current state
        if "pagination" in all_data:
            all_data["pagination"]["currentPage"] = page_count + 1

        page_count += 1

    return all_data

def fetch_organizations_from_url(base_url: str, org_urls: Union[str, List[str]]) -> List[Dict]:
    """
    Fetch organizations from one or more URLs

    Args:
        base_url: The base URL for resolving relative URLs
        org_urls: A single URL string or list of URLs to fetch

    Returns:
        List of organization dictionaries
    """
    organizations = []

    if isinstance(org_urls, str):
        org_urls = [org_urls]

    for url in org_urls:
        # Resolve relative URLs
        if not url.startswith('http'):
            url = urljoin(base_url, url)

        logger.info(f"Fetching organization from {url}")
        org_data = fetch_oparl_data(url)
        if org_data:
            if "data" not in org_data:
                logger.warning(f"No 'data' field found in response from {url}")

            org_data = org_data.get('data', org_data)
            if isinstance(org_data, list):
                # If it's a list of organizations, add them all
                for org in org_data:
                    if org.get('type') == 'https://schema.oparl.org/1.1/Organization':
                        organizations.append(org)
            elif isinstance(org_data, dict) and org_data.get('type') == 'https://schema.oparl.org/1.1/Organization':
                # If it's a single organization, add it
                organizations.append(org_data)
        else:
            logger.warning(f"Failed to fetch organization data from {url}")

    return organizations

def extract_organizations(oparl_data: Union[Dict, List], base_url: str) -> List[Dict]:
    """
    Extract organizations from OPARL data, handling different data types

    Args:
        oparl_data: The OPARL data (dict or list)
        base_url: The base URL for resolving relative URLs

    Returns:
        List of organization dictionaries
    """
    organizations = []

    # Case 1: Direct list of organizations
    if isinstance(oparl_data, list):
        for item in oparl_data:
            if item.get('type') == 'https://schema.oparl.org/1.1/Organization':
                organizations.append(item)

    # Case 2: Dictionary - could be System, Body, or single Organization
    elif isinstance(oparl_data, dict):
        data_type = oparl_data.get('type')

        # Case 2a: System object - follow body link
        if data_type == 'https://schema.oparl.org/1.1/System':
            body_url = oparl_data.get('body')
            if body_url:
                logger.info(f"Found system with body URL: {body_url}")
                # Resolve relative URL if needed
                if not body_url.startswith('http'):
                    body_url = urljoin(base_url, body_url)

                # Fetch body data
                body_data = fetch_oparl_data(body_url)
                if body_data and "data" in body_data:
                    # Extract organizations from body
                    for body_elem in body_data.get("data", []):
                        if "organization" in body_elem:
                            org_urls = body_elem.get("organization")
                        if org_urls:
                            organizations = fetch_organizations_from_url(body_url, org_urls)
                else:
                    logger.warning(f"Failed to fetch body data from {body_url}")

        # Case 2b: Body object - follow organization links
        elif data_type == 'https://schema.oparl.org/1.1/Body':
            org_urls = oparl_data.get('data').get('organization')
            if org_urls:
                organizations = fetch_organizations_from_url(base_url, org_urls)
            else:
                logger.warning("No organization links found in Body data")

        # Case 2c: Single organization
        elif data_type == 'https://schema.oparl.org/1.1/Organization':
            organizations.append(oparl_data)

    return organizations

def organization_exists(db: Session, organization_id: str) -> bool:
    """
    Check if an organization with the given ID already exists in the database

    Args:
        db: Database session
        organization_id: The ID of the organization to check

    Returns:
        True if the organization exists, False otherwise
    """
    return db.get(Organization, organization_id) is not None

def save_organizations(db: Session, organizations: List[Dict]) -> int:
    """
    Save organizations to the database

    Args:
        db: Database session
        organizations: List of organization dictionaries

    Returns:
        Number of organizations saved
    """
    saved_count = 0

    for org_data in organizations:
        org_id = org_data.get('id')
        if not org_id:
            logger.warning("Skipping organization without ID")
            continue

        if organization_exists(db, org_id):
            logger.info(f"Organization {org_id} already exists, skipping")
            continue

        try:
            # Convert OPARL data to our Organization model
            organization = Organization(
                id=org_id,
                type=org_data.get('type', 'https://schema.oparl.org/1.1/Organization'),
                body=org_data.get('body', ''),
                name=org_data.get('name', ''),
                short_name=org_data.get('shortName'),
                start_date=datetime.fromisoformat(org_data.get('startDate')) if org_data.get('startDate') else None,
                created=datetime.fromisoformat(org_data.get('created')) if org_data.get('created') else datetime.now(),
                modified=datetime.fromisoformat(org_data.get('modified')) if org_data.get('modified') else datetime.now()
            )

            db.add(organization)
            db.commit()
            db.refresh(organization)
            logger.info(f"Saved organization: {organization.name} ({organization.id})")
            saved_count += 1
        except Exception as e:
            logger.error(f"Error saving organization {org_id}: {e}")
            db.rollback()

    return saved_count

def scrape_oparl_organizations(oparl_url: str) -> int:
    """
    Main function to scrape OPARL organizations and save them to the database

    Args:
        oparl_url: The URL of the OPARL API endpoint

    Returns:
        Number of organizations saved
    """
    # Fetch the OPARL data
    oparl_data = fetch_oparl_data(oparl_url)
    if not oparl_data:
        return 0

    # Extract organizations
    organizations = extract_organizations(oparl_data, oparl_url)
    if not organizations:
        logger.info("No organizations found in the OPARL data")
        return 0

    logger.info(f"Found {len(organizations)} organizations in OPARL data")

    # Get database session
    db = next(get_db())

    try:
        # Save organizations to database
        saved_count = save_organizations(db, organizations)
        logger.info(f"Successfully saved {saved_count} organizations")
        return saved_count
    finally:
        db.close()

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Scrape OPARL organizations and add them to the database')
    parser.add_argument('url', help='URL of the OPARL API endpoint')
    args = parser.parse_args()

    logger.info("Starting OPARL organization scraper")
    count = scrape_oparl_organizations(args.url)
    logger.info(f"Scraping complete. Saved {count} organizations.")