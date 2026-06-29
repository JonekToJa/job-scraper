"""
Adzuna jobs API — https://developer.adzuna.com/

This is the source that actually covers the whole Polish market (it aggregates
pracuj.pl and friends), across every role type — including Poznań customer
service / desk jobs that the tech boards don't carry. It's a real JSON API: no
browser, no scraping.

Requires a FREE app_id + app_key (https://developer.adzuna.com/signup, no card).
Drop them into config.json as "adzuna_app_id" / "adzuna_app_key" (or the
ADZUNA_APP_ID / ADZUNA_APP_KEY env vars) and this source switches on
automatically. With no key, it's simply skipped.
"""
import os
from typing import List, Optional

import requests

from schemas.offer import Offer
from utils.get_request import DEFAULT_HEADERS

API_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"


def get_credentials(app_id: Optional[str] = None, app_key: Optional[str] = None):
    """Return (app_id, app_key) from explicit args or the environment, or None."""
    app_id = app_id or os.environ.get("ADZUNA_APP_ID")
    app_key = app_key or os.environ.get("ADZUNA_APP_KEY")
    if app_id and app_key:
        return app_id, app_key
    return None


def search(
    query: str,
    location: Optional[str] = None,
    country: str = "pl",
    max_age_days: Optional[int] = None,
    app_id: Optional[str] = None,
    app_key: Optional[str] = None,
    max_pages: int = 3,
    results_per_page: int = 50,
) -> List[Offer]:
    """
    Search Adzuna for `query` in `country` (optionally narrowed to `location`),
    newest first, within `max_age_days`.

    Returns [] if no credentials are configured (the source is just skipped).
    """
    creds = get_credentials(app_id, app_key)
    if not creds:
        return []
    app_id, app_key = creds

    offers: List[Offer] = []
    seen = set()

    for page in range(1, max_pages + 1):
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": results_per_page,
            "what": query,
            "sort_by": "date",
            "content-type": "application/json",
        }
        if location:
            params["where"] = location
        if max_age_days:
            params["max_days_old"] = max_age_days

        url = API_URL.format(country=country, page=page)
        try:
            resp = requests.get(url, params=params, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:  # noqa: BLE001 - one bad page shouldn't kill the source
            print(f"  Adzuna [{query}] page {page} failed: {e}")
            break

        results = data.get("results", [])
        if not results:
            break

        for job in results:
            title = job.get("title")
            url_ = job.get("redirect_url")
            if not title or not url_ or url_ in seen:
                continue
            seen.add(url_)
            offers.append(Offer(title=title, url=url_))

        if len(results) < results_per_page:
            break

    return offers
