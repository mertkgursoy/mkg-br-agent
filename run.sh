#!/usr/bin/env bash
# Start BR Agent in the FOREGROUND (logs on screen; Ctrl+C to stop).
# Usage:  ./run.sh [port]     (default port 8765)
set -e
cd "$(dirname "$0")"
umask 077   # the log and .env/settings.json hold board data: yours only
PORT="${1:-8765}"
echo "▶ BR Agent starting → http://127.0.0.1:$PORT   (Ctrl+C to stop)"
PY=python3; [ -x venv/bin/python ] && PY=venv/bin/python   # the venv START.command made
exec "$PY" app.py "$PORT"
