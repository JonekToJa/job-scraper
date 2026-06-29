#!/usr/bin/env bash
#
# One-time local setup for macOS.
# Creates a Python virtualenv, installs dependencies, and initializes the DB.
#
set -euo pipefail
cd "$(dirname "$0")"

# --- Pick a Python interpreter (prefer 3.11/3.12, fall back to python3) ---
PYBIN=""
for c in python3.12 python3.11 python3; do
  if command -v "$c" >/dev/null 2>&1; then PYBIN="$c"; break; fi
done
if [ -z "$PYBIN" ]; then
  echo "❌ No python3 found. Install it with:  brew install python@3.11"
  exit 1
fi
echo "==> Using $("$PYBIN" --version) ($PYBIN)"

# --- Virtualenv ---
if [ ! -d .venv ]; then
  echo "==> Creating virtual environment (.venv)"
  "$PYBIN" -m venv .venv
fi

# --- Dependencies ---
echo "==> Upgrading pip"
./.venv/bin/python -m pip install --quiet --upgrade pip
echo "==> Installing dependencies (this can take a minute)"
./.venv/bin/python -m pip install -r requirements.txt

# --- Runtime files the app expects ---
[ -f urls_to_skip.txt ] || : > urls_to_skip.txt

# --- Database ---
# The app creates its table from SQLAlchemy metadata on startup (the upstream
# alembic "initial" migration is empty), so we initialize the same way here.
echo "==> Initializing SQLite database (database.db)"
./.venv/bin/python -c "from config.database import engine; from models.offer import Offer; Offer.metadata.create_all(bind=engine); print('   table ready')"

cat <<'EOF'

✅ Setup complete.

   Collect offers : ./scrape.sh        (or: make scrape)
   Browse offers  : ./serve.sh         (or: make serve)  → http://127.0.0.1:8000
   Edit settings  : open config.json    (or: make config)

Note: 8 of 11 scrapers work out of the box. justjoin.it, pracuj.pl and
nofluffjobs use Selenium and need Google Chrome:  brew install --cask google-chrome
EOF
