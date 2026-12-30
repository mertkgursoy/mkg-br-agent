#!/usr/bin/env bash
# Start BR Agent in the BACKGROUND (nohup). Logs: br-agent.log
# Usage:  ./start.sh [port]     (default port 8765)
cd "$(dirname "$0")"
umask 077   # the log and .env/settings.json hold board data: yours only
PORT="${1:-8765}"
if pgrep -f "app.py $PORT" >/dev/null; then
  echo "⚠ Already running (port $PORT). Run ./stop.sh $PORT first."; exit 1
fi
PY=python3; [ -x venv/bin/python ] && PY=venv/bin/python   # the venv START.command made
nohup "$PY" -u app.py "$PORT" > br-agent.log 2>&1 &
sleep 2
PID="$(pgrep -f "app.py $PORT" | head -1)"
if [ -n "$PID" ]; then
  echo "▶ BR Agent started in the background → http://127.0.0.1:$PORT  (PID $PID)"
  echo "   The panel opens in your browser. Panel link (with its key): grep 'Panel link' br-agent.log"
  echo "   Follow logs: ./logs.sh    ·    Stop: ./stop.sh $PORT"
else
  echo "❌ Failed to start — check the log: tail br-agent.log"; exit 1
fi
