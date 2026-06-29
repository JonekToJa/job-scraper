#!/usr/bin/env bash
#
# Run all configured scrapers and store new offers in the SQLite database.
# Edit config.json to control which sites/searches are scraped.
#
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "❌ No virtualenv found. Run ./setup.sh first."
  exit 1
fi

echo "==> Scraping job offers (this can take a while)…"
exec ./.venv/bin/python main.py
