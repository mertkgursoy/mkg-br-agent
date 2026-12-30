#!/usr/bin/env bash
# Stop BR Agent.
# Usage:  ./stop.sh [port]     (default port 8765)
cd "$(dirname "$0")"
PORT="${1:-8765}"
if pgrep -f "app.py $PORT" >/dev/null; then
  pkill -f "app.py $PORT"; sleep 1
  echo "■ BR Agent stopped (port $PORT)."
else
  echo "BR Agent is not running (port $PORT)."
fi
