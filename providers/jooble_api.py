"""
Jooble jobs API — https://jooble.org/api/about

Jooble aggregates listings from across the Polish market (it was in the original
config, but the *scraper* kept getting 403'd by anti-bot). The official API is
the sanctioned way in: a real JSON endpoint, no browser, Poland-wide coverage
across all role types.

Requires a FREE API key (https://jooble.org/api/about — request a key, no card).
Put it in config.json as "jooble_api_key" (or the JOOBLE_API_KEY env var) and
this source switches on automatically. With no key, it's simply skipped.
"""
import os
from datetime import datetime, timezone, timedelta
from typing import List, Optional

import requests

from schemas.offer import Offer
from utils.get_request import DEFAULT_HEADERS

API_URL = "https://jooble.org/api/{key}"


def get_api_key(api_key: Optional[str] = None) -> Optional[str]:
    """Return the key from an explicit arg or the environment, or None."""
    return (api_key or os.environ.get("JOOBLE_API_KEY")) or None


def _is_recent(updated: Optional[str], max_age_days: Optional[int]) -> bool:
    if not max_age_days or not updated:
        return True
    try:
        dt = datetime.fromisoformat(updated.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
    except (ValueError, AttributeError):
        return True
    return dt >= datetime.now(timezone.utc) - timedelta(days=max_age_days)


def search(
    query: str,
    location: Optional[str] = None,
    max_age_days: Optional[int] = None,
    api_key: Optional[str] = None,
    max_pages: int = 3,
) -> List[Offer]:
    """
    Search Jooble for `query` (optionally narrowed to `location`).

    Returns [] if no key is configured (the source is just skipped).
    """
    key = get_api_key(api_key)
    if not key:
        return []

    offers: List[Offer] = []
    seen = set()

    for page in range(1, max_pages + 1):
        body = {"keywords": query, "page": str(page)}
        if location:
            body["location"] = location

        try:
            resp = requests.post(
                API_URL.format(key=key), json=body, headers=DEFAULT_HEADERS, timeout=15
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:  # noqa: BLE001 - one bad page shouldn't kill the source
            print(f"  Jooble [{query}] page {page} failed: {e}")
            break

        jobs = data.get("jobs", [])
        if not jobs:
            break

        for job in jobs:
            if not _is_recent(job.get("updated"), max_age_days):
                continue
            title = job.get("title")
            url = job.get("link")
            if title and url and url not in seen:
                seen.add(url)
                offers.append(Offer(title=title, url=url))

        if len(jobs) < 20:  # Jooble returns ~20 per page; short page = last page
            break

    return offers
