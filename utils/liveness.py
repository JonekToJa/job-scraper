from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Tuple

import requests

from config.database import get_db
from service.offer_service import OfferService
from utils.get_request import DEFAULT_HEADERS


def _check(item: Tuple[int, str]) -> Tuple[int, Optional[bool]]:
    """
    Returns (offer_id, dead?) where dead? is:
      True  -> listing is definitively gone (404/410)
      False -> still reachable
      None  -> inconclusive (network error / block) — leave the offer alone
    """
    _id, url = item
    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=10, allow_redirects=True)
        if resp.status_code in (404, 410):
            return _id, True
        return _id, False
    except requests.RequestException:
        return _id, None


def refresh_expired(session=None, max_workers: int = 8) -> int:
    """
    Re-check every active (New/Interested/Visited, not-yet-expired) offer and mark
    the dead ones as expired so they drop off the active board. Offers you've
    pursued (Applied/Interview/Offer) or blacklisted are never touched.

    Returns the number of offers newly marked expired.
    """
    own_session = session is None
    if own_session:
        session = next(get_db())

    service = OfferService(session)
    active = service.get_active_offers()
    if not active:
        return 0

    print(f"Liveness check: re-validating {len(active)} active offer(s)...")
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        verdicts = list(pool.map(_check, active))

    dead = [oid for oid, is_dead in verdicts if is_dead is True]
    alive = [oid for oid, is_dead in verdicts if is_dead is False]

    service.mark_expired(dead)
    service.touch_checked(alive)
    print(f"Liveness check: {len(dead)} expired, {len(alive)} still live.")
    return len(dead)
