import os

from tasks.run_all_scrapers import run_all_scraper
from tasks.run_api_sources import run_api_sources
from utils.ensure_schema import init_db
from utils.get_config import get_config

if not os.path.exists("urls_to_skip.txt"):
    with open("urls_to_skip.txt", "w") as f:
        f.write("")

config = get_config()

worksheet_url = config["url"]
# Get the list of websites from configuration
websites = config.get("websites", [])
# Get the maximum offer duration from configuration
max_offer_duration_days = config["max_offer_duration_days"]
keywords_to_pass = config["keywords_to_pass"]
export_type = config["export_type"]

if export_type == "db":
    # Create the offers table if needed and upgrade its schema in place.
    init_db()


def main() -> None:
    """
    Fetch jobs into the tracker.

    Primary path is real JSON APIs (The Muse, justjoin.it) — no browser, no
    Selenium, nothing to click. The old HTML/Selenium scrapers are off by
    default (they need Chrome and break on site redesigns); enable them with
    "use_legacy_scrapers": true in config.json.
    """
    api_searches = config.get("api_searches", [])
    if api_searches:
        run_api_sources(
            api_searches,
            location=config.get("location", "Poznań"),
            include_remote=config.get("include_remote", True),
            country=config.get("country", "Poland"),
            # APIs aggregate slower-moving listings than the Polish job boards,
            # so they get a wider freshness window than max_offer_duration_days.
            max_age_days=config.get("api_max_age_days", max_offer_duration_days),
            keywords_to_pass=keywords_to_pass,
            muse_api_key=config.get("themuse_api_key"),
            adzuna_app_id=config.get("adzuna_app_id"),
            adzuna_app_key=config.get("adzuna_app_key"),
            jooble_api_key=config.get("jooble_api_key"),
        )

    if config.get("use_legacy_scrapers", False):
        run_all_scraper(
            websites,
            worksheet_url,
            export_type,
            max_offer_duration_days,
            keywords_to_pass,
        )


if __name__ == '__main__':
    main()
