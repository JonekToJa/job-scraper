#!/usr/bin/env bash
#
# Double-click launcher for the Job Application Tracker.
# Starts the web app, opens it in your browser, and fetches fresh jobs.
#
cd "$(dirname "$0")" || exit 1

PORT="${PORT:-8000}"
URL="http://127.0.0.1:${PORT}"

echo "==> Job Application Tracker"

# First run: create the venv + install dependencies + init the database.
if [ ! -d .venv ]; then
  echo "==> First run — setting things up (this can take a couple of minutes)…"
  if ! ./setup.sh; then
    echo "Setup failed. See the messages above."
    read -r -p "Press Enter to close…"
    exit 1
  fi
fi

# Start the web server unless one is already running on this port.
SERVER_PID=""
if curl -sf -o /dev/null "$URL"; then
  echo "==> Web app already running at $URL"
else
  echo "==> Starting web app…"
  ./.venv/bin/uvicorn server:app --host 127.0.0.1 --port "$PORT" >> server.log 2>&1 &
  SERVER_PID=$!
  trap '[ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null' EXIT
  for _ in $(seq 1 40); do
    curl -sf -o /dev/null "$URL" && break || sleep 0.5
  done
fi

# Open it in the default browser.
open "$URL" >/dev/null 2>&1 || true

# Fetch fresh jobs — progress shows below; refresh the page as results land.
echo "==> Fetching new jobs… (refresh the page in your browser as they arrive)"
./.venv/bin/python main.py || echo "(some scrapers reported errors — see above)"

echo
echo "✅ Done fetching. Browse your jobs at $URL"
if [ -n "$SERVER_PID" ]; then
  echo "   The web app stays open here. Close this window (or press Ctrl-C) to stop it."
  wait "$SERVER_PID"
fi
