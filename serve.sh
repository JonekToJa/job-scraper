#!/usr/bin/env bash
#
# Start the local web app to browse and filter the scraped offers.
# Opens your browser automatically. Press Ctrl-C to stop.
#
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "❌ No virtualenv found. Run ./setup.sh first."
  exit 1
fi

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
URL="http://${HOST}:${PORT}"

echo "==> Starting Job-scraper server at ${URL}  (Ctrl-C to stop)"
# Open the browser a moment after the server comes up.
( sleep 2; open "$URL" >/dev/null 2>&1 || true ) &

exec ./.venv/bin/uvicorn server:app --host "$HOST" --port "$PORT" --reload
