# Running job-scraper locally on macOS

A quick, no-Docker path to scrape job offers and browse them in a local web app.

## Easiest: the Desktop shortcut

After running `./setup.sh` once, just **double-click `Job Tracker.command` on your Desktop**. It
starts the web app, opens it in your browser, and fetches fresh jobs automatically — then leaves
the app running so you can keep browsing. (The first double-click runs setup for you if needed.)

> macOS may ask once whether to allow Terminal to run it — click Open. To recreate the shortcut,
> see [How the Desktop shortcut works](#how-the-desktop-shortcut-works).

## TL;DR

```bash
./setup.sh     # one time: venv + dependencies + database   (or: make setup)
./scrape.sh    # collect offers into the local database      (or: make scrape)
./serve.sh     # browse + filter offers in your browser      (or: make serve)
```

`serve.sh` opens <http://127.0.0.1:8000> automatically. Press `Ctrl-C` to stop.

## What each entry point does

| Command | What it does |
|---|---|
| `./setup.sh` / `make setup` | Creates a `.venv`, installs the (cleaned) dependencies, initializes `database.db`. Re-runnable. |
| `./scrape.sh` / `make scrape` | Runs every scraper listed in `config.json` and saves new offers to the database. |
| `./serve.sh` / `make serve` | Starts the **application tracker** web UI (search, filter, move jobs through stages). |
| `./launch.command` / `make launch` | One-shot: starts the app, opens the browser, and fetches fresh jobs. Same thing the Desktop shortcut runs. |
| `make config` | Opens `config.json` in your default editor. |
| `make reset` | Deletes `database.db` to start with an empty list. |
| `make clean` | Removes `.venv` and `__pycache__`. |

## The application tracker

`make serve` opens a tracker (not just a list). Each scraped job moves through a funnel —
**New → Interested → Visited → Applied → Interview → Offer**, plus **Rejected** and
**Blacklisted** — shown as tabs with live counts.

- **Click a job title** → it opens in a new tab, is marked **Visited**, and when you switch back
  the app asks *"Did you apply?"* — confirm to move it to **Applied**.
- **Status dropdown** on each row moves a job to any stage manually.
- **🚫 Blacklist** hides a job and guarantees it's never re-added on future scrapes.
- **Notes** field per row, saved as you type.
- **Expiry:** every `make scrape` re-checks your active jobs and marks any whose listing has gone
  offline as **Expired** (they drop off the board but are kept so they don't come back). Jobs
  you've Applied to or beyond are never auto-expired.

## Configuring what gets scraped

Everything is driven by [`config.json`](config.json):

- **`websites`** — list of `{ "url", "tag" }` entries. The `url` is a search/results page from a supported site; `tag` is a free-text label you can later filter by in the web UI. **See [SEARCH_GUIDE.md](SEARCH_GUIDE.md)** for every supported site, the URL parameters each one accepts, and how to combine them — plus the README's [URL examples](README.md#supported-websites-and-url-configuration).
- **`keywords_to_pass`** — offers whose title contains any of these words are skipped (case-insensitive). The bundled config uses `programista`/`developer`/`deweloper` to strip dev-job noise.
- **`max_offer_duration_days`** — skip offers older than N days (`null` = no limit).
- **`export_type`** — keep this as `"db"` to use the browsable web app. (`"excel"` and `"googlesheet"` are also supported but have no local UI.)
- **`url`** — only used when `export_type` is `"googlesheet"`.

## Supported scrapers

Work out of the box (plain HTTP): **bulldogjob, indeed, it.pracuj.pl, jooble, olx, theprotocol, useme** (and pracuj.pl base).

Need **Google Chrome** (Selenium): **justjoin.it, pracuj.pl, nofluffjobs**. Install once:

```bash
brew install --cask google-chrome
```

The matching ChromeDriver is downloaded automatically by `webdriver-manager`.

## How the Desktop shortcut works

`Job Tracker.command` on your Desktop is a tiny script that runs [`launch.command`](launch.command)
in this repo (which is what `make launch` runs too). To (re)create it:

```bash
printf '#!/bin/bash\nexec "%s/launch.command"\n' "$PWD" > ~/Desktop/"Job Tracker.command"
chmod +x ~/Desktop/"Job Tracker.command"
```

If you move this project folder, recreate the shortcut so its path stays correct. You can also give
it a nicer icon: select it in Finder, ⌘I, then paste an image onto the icon in the top-left.

## Notes

- Python 3.11+ recommended (`setup.sh` auto-detects `python3.11`/`python3.12`, else `python3`). Install with `brew install python@3.11`.
- The data lives in a single `database.db` SQLite file in this folder. Delete it (`make reset`) to start over.
- Dependencies were trimmed for macOS — the original Windows `pip freeze` is kept in `requirements.original.txt`.
- `config.json` is tuned for a PM/UX/customer-care/desk search (remote + Poznań). The author's original IT/Python config is preserved in `config.example.json`.
- Override host/port: `HOST=0.0.0.0 PORT=9000 ./serve.sh`.
