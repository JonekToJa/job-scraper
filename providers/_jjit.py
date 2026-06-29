"""
Shared client for the "Just Join IT" group's v2 offers API, used by both
justjoin.it (tech) and rocketjobs.pl (non-tech). They expose the identical
JSON shape (`{"data": [...], "meta": {"nextPage": ...}}`) at different hosts.

No browser, no key. The endpoint has no usable server-side keyword/city filter
and boosts paid listings to the top, so we page through a bounded number of
pages and filter client-side by keyword, location/remote and recency.
"""
from datetime import datetime, timezone, timedelta
from typing import List, Optional

import requests

from schemas.offer import Offer

# The v2 API requires the "Version: 2" header; without it the response differs.
BASE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Version": "2",
}


def _is_recent(published: Optional[str], max_age_days: Optional[int]) -> bool:
    if not max_age_days or not published:
        return True
    try:
        dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return True
    return dt >= datetime.now(timezone.utc) - timedelta(days=max_age_days)


def _matches(title: str, keywords: List[str]) -> bool:
    if not keywords:
        return True
    lowered = title.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def search_offers(
    api_url: str,
    offer_url_template: str,
    keywords: List[str],
    location: Optional[str] = None,
    include_remote: bool = True,
    max_age_days: Optional[int] = None,
    max_pages: int = 10,
) -> List[Offer]:
    """
    Page through a JJIT-group feed and keep offers whose title matches any of
    `keywords` and that are in `location` (or remote, if `include_remote`) and
    recent enough.

    Args:
        api_url: the v2 offers endpoint (justjoin or rocketjobs).
        offer_url_template: ``str.format(slug=...)`` template for the public URL.
        keywords: title keywords to include.
        location: city to keep (substring match). Falsy = any city.
        include_remote: also keep offers whose workplaceType is "remote".
        max_age_days: drop offers older than this many days.
        max_pages: how many pages to scan before stopping.

    Returns:
        List[Offer]: title + offer URL for each matching job.
    """
    offers: List[Offer] = []
    seen = set()
    loc = (location or "").strip().lower()
    page = 1

    while page <= max_pages:
        try:
            resp = requests.get(api_url, params={"page": page}, headers=BASE_HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:  # noqa: BLE001 - one bad page shouldn't kill the source
            print(f"  {api_url} page {page} failed: {e}")
            break

        items = data.get("data", [])
        if not items:
            break

        for offer in items:
            title = offer.get("title") or ""
            slug = offer.get("slug")
            if not title or not slug:
                continue
            if not _matches(title, keywords):
                continue

            city = (offer.get("city") or "").strip().lower()
            workplace = (offer.get("workplaceType") or "").lower()
            location_ok = (
                not loc
                or loc in city
                or (include_remote and workplace == "remote")
            )
            if not location_ok:
                continue
            if not _is_recent(offer.get("publishedAt"), max_age_days):
                continue

            url = offer_url_template.format(slug=slug)
            if url in seen:
                continue
            seen.add(url)
            offers.append(Offer(title=title, url=url))

        if not (data.get("meta") or {}).get("nextPage"):
            break
        page += 1

    return offers
