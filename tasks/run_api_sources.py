"""
Fetch jobs from real JSON APIs — no browser, no Selenium, nothing to click,
and no HTML that breaks on every site redesign.

Reuses run_all_scraper's save pipeline (liveness refresh, blacklist skip,
exclusion-keyword filter, URL de-dup via OfferService) but pulls from APIs
instead of scraping pages. Each search spec maps a role to its sources:

    {"tag": "PM", "muse_category": "Product Management",
     "keywords": ["product manager", "product owner", "product"]}

- `muse_category` -> The Muse (covers PM / UX / customer-service in Poland)
- `keywords`      -> justjoin.it (tech board; filtered by these title keywords)
"""
from typing import Dict, List, Optional

from config.database import get_db
from providers import adzuna_api, jooble_api, justjoinit_api, rocketjobs_api, themuse_api
from service.offer_service import OfferService
from utils.urls_to_skip import get_urls_to_skip
from utils.validate_title_keywords import check_title


def run_api_sources(
    searches: List[Dict],
    location: str = "Poznań",
    include_remote: bool = True,
    country: str = "Poland",
    max_age_days: Optional[int] = None,
    keywords_to_pass: Optional[List[str]] = None,
    muse_api_key: Optional[str] = None,
    adzuna_app_id: Optional[str] = None,
    adzuna_app_key: Optional[str] = None,
    jooble_api_key: Optional[str] = None,
) -> None:
    """Run every configured API search and store new, non-excluded offers."""
    adzuna_on = adzuna_api.get_credentials(adzuna_app_id, adzuna_app_key) is not None
    jooble_on = jooble_api.get_api_key(jooble_api_key) is not None
    # Refresh expiry on already-stored offers first (same as the scraper run).
    from utils.liveness import refresh_expired
    refresh_expired()

    if not searches:
        print("No API searches configured.")
        return

    urls_to_skip = get_urls_to_skip()
    service = OfferService(next(get_db()))
    seen = set()
    added = 0

    for spec in searches:
        tag = spec.get("tag")
        keywords = spec.get("keywords") or []
        muse_category = spec.get("muse_category")
        query = spec.get("query")

        # Gather (source-label, offers) batches, isolating each source so one
        # failing API can't abort the whole run.
        batches = []
        if adzuna_on and query:
            try:
                batches.append((
                    "adzuna",
                    adzuna_api.search(
                        query, location, max_age_days=max_age_days,
                        app_id=adzuna_app_id, app_key=adzuna_app_key,
                    ),
                ))
            except Exception as e:  # noqa: BLE001
                print(f"[{tag}] Adzuna failed: {e}")
        if jooble_on and query:
            try:
                batches.append((
                    "jooble",
                    jooble_api.search(
                        query, location, max_age_days=max_age_days, api_key=jooble_api_key,
                    ),
                ))
            except Exception as e:  # noqa: BLE001
                print(f"[{tag}] Jooble failed: {e}")
        if muse_category:
            try:
                batches.append((
                    "themuse.com",
                    themuse_api.search(muse_category, country, max_age_days, api_key=muse_api_key),
                ))
            except Exception as e:  # noqa: BLE001
                print(f"[{tag}] The Muse failed: {e}")
        if keywords:
            # justjoin.it = tech roles, rocketjobs.pl = non-tech (same API).
            for label, module in (("justjoin.it", justjoinit_api), ("rocketjobs.pl", rocketjobs_api)):
                try:
                    batches.append((
                        label,
                        module.search(keywords, location, include_remote, max_age_days),
                    ))
                except Exception as e:  # noqa: BLE001
                    print(f"[{tag}] {label} failed: {e}")

        for website, offers in batches:
            kept = 0
            for offer in offers:
                if offer.url in seen or offer.url in urls_to_skip:
                    continue
                seen.add(offer.url)
                if check_title(offer.title, keywords_to_pass):
                    continue
                if service.repository.offer_exists_by_url(offer.url):
                    continue
                service.create(data=offer, website=website, tag=tag)
                kept += 1
                added += 1
            print(f"[{tag}] {website}: {len(offers)} fetched, {kept} new")

    print(f"\nAPI fetch complete: {added} new offer(s) added.")
