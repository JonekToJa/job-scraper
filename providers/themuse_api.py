"""
The Muse public jobs API — https://www.themuse.com/developers/api/v2

A real JSON API: no browser, no Selenium, nothing to click, and it doesn't
break when the site changes its HTML. No API key is required (a free key only
raises the rate limit). We query one role *category* at a time, scoped to a
country, and keep only recent postings.

Confirmed live categories for Poland: "Product Management", "Design and UX",
"Customer Service".
"""
from datetime import datetime, timezone, timedelta
from typing import List, Optional

import requests

from schemas.offer import Offer
from utils.get_request import DEFAULT_HEADERS

API_URL = "https://www.themuse.com/api/public/jobs"


def _is_recent(published: Optional[str], max_age_days: Optional[int]) -> bool:
    """True if `published` (ISO 8601) is within max_age_days. Unparseable -> kept."""
    if not max_age_days or not published:
        return True
    try:
        dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return True
    return dt >= datetime.now(timezone.utc) - timedelta(days=max_age_days)


def _location_relevant(locations: list) -> bool:
    """
    The Muse's ``location=Poland`` filter is loose — it returns global
    "Flexible / Remote" roles, many anchored to a US city (e.g. "Phoenix, AZ").
    Keep only jobs that are either in Poland or purely remote (no specific
    foreign city), so a Poznań-based seeker isn't flooded with US-only roles.
    """
    names = [(loc.get("name") or "").lower() for loc in (locations or [])]
    if not names:
        return True
    if any("poland" in n for n in names):
        return True
    return all(("remote" in n or "flexible" in n) for n in names)


def search(
    category: str,
    country: str = "Poland",
    max_age_days: Optional[int] = None,
    max_pages: int = 5,
    api_key: Optional[str] = None,
) -> List[Offer]:
    """
    Fetch jobs for one Muse category in `country`.

    Args:
        category: a Muse category, e.g. "Product Management".
        country: location filter passed to the API (e.g. "Poland").
        max_age_days: drop postings older than this many days.
        max_pages: how many pages (20 jobs each) to scan.
        api_key: optional Muse API key to raise rate limits.

    Returns:
        List[Offer]: title + landing-page URL for each matching job.
    """
    offers: List[Offer] = []

    for page in range(max_pages):
        params = {"category": category, "location": country, "page": page}
        if api_key:
            params["api_key"] = api_key

        try:
            resp = requests.get(API_URL, params=params, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:  # noqa: BLE001 - one bad page shouldn't kill the source
            print(f"  The Muse [{category}] page {page} failed: {e}")
            break

        results = data.get("results", [])
        if not results:
            break

        for job in results:
            if not _is_recent(job.get("publication_date"), max_age_days):
                continue
            if not _location_relevant(job.get("locations")):
                continue
            title = job.get("name")
            url = (job.get("refs") or {}).get("landing_page")
            if title and url:
                offers.append(Offer(title=title, url=url))

        if page + 1 >= data.get("page_count", 0):
            break

    return offers
