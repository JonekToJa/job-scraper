"""
rocketjobs.pl v2 JSON API — justjoin.it's NON-tech sister site (same company,
same API shape). This is the keyless source for Polish office / business roles
the tech boards don't carry: customer service, sales, marketing, finance,
admin, HR, etc. — across real Polish cities.

No browser, no key. Shared paging/filtering logic lives in providers/_jjit.py.
"""
from typing import List, Optional

from schemas.offer import Offer
from providers._jjit import search_offers

API_URL = "https://api.rocketjobs.pl/v2/user-panel/offers"
OFFER_URL = "https://rocketjobs.pl/oferta-pracy/{slug}"


def search(
    keywords: List[str],
    location: Optional[str] = None,
    include_remote: bool = True,
    max_age_days: Optional[int] = None,
    max_pages: int = 10,
) -> List[Offer]:
    """Search rocketjobs.pl for offers matching `keywords` in `location`/remote."""
    return search_offers(
        API_URL, OFFER_URL, keywords, location, include_remote, max_age_days, max_pages
    )
