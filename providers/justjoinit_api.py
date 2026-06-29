"""
justjoin.it v2 JSON API — the API replacement for the old Selenium justjoin
scraper (no browser, no chromedriver, nothing to click).

justjoin is a tech board, so this is most useful for product/UX-in-tech roles.
The shared paging/filtering logic lives in providers/_jjit.py (rocketjobs.pl
uses the same API shape).
"""
from typing import List, Optional

from schemas.offer import Offer
from providers._jjit import search_offers

API_URL = "https://api.justjoin.it/v2/user-panel/offers"
OFFER_URL = "https://justjoin.it/job-offer/{slug}"


def search(
    keywords: List[str],
    location: Optional[str] = None,
    include_remote: bool = True,
    max_age_days: Optional[int] = None,
    max_pages: int = 10,
) -> List[Offer]:
    """Search justjoin.it for offers matching `keywords` in `location`/remote."""
    return search_offers(
        API_URL, OFFER_URL, keywords, location, include_remote, max_age_days, max_pages
    )
