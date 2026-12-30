#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────
# BR Agent — double-click launcher for macOS / Linux.
# Creates a private virtual environment on first run, installs the few
# dependencies, starts the panel and opens it in your browser.
# Nothing is installed system-wide; everything lives in ./venv.
# ─────────────────────────────────────────────────────────────────────────
set -euo pipefail
cd "$(dirname "$0")"
umask 077   # the log and .env/settings.json hold board data: yours only

PORT="${1:-8765}"
VENV="venv"
PY=""

printf '\n  BR Agent — starting up\n  ----------------------\n'

# 0 · "already running?" is decided by app.py itself: it opens the panel only if the program on
#     the port proves it holds this install's access key (a bare HTTP 200 could be anyone's).

# 1 · find a usable Python 3
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then
    if "$cand" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,9) else 1)' 2>/dev/null; then
      PY="$cand"; break
    fi
  fi
done
if [ -z "$PY" ]; then
  printf '  ✗ Python 3.9+ was not found.\n    Install it from https://www.python.org/downloads/ and run this again.\n\n'
  read -r -p "  Press Return to close…" _ || true
  exit 1
fi

# 2 · virtual environment + dependencies (first run only)
if [ ! -d "$VENV" ]; then
  printf '  · first run: creating a private environment…\n'
  "$PY" -m venv "$VENV"
  "$VENV/bin/python" -m pip install --upgrade pip --quiet
  printf '  · installing dependencies…\n'
  if ! "$VENV/bin/python" -m pip install -r requirements.txt --quiet; then
    rm -rf "$VENV"                      # so the next start tries the install again
    printf '  ✗ installing the dependencies failed (see the messages above). Check the internet connection and run this again.\n\n'
    read -r -p "  Press Enter to close… " _ || true
    exit 1
  fi
  printf '  ✓ ready\n'
fi

# 3 · a "BR Agent" shortcut on the desktop, once (delete it and it stays deleted)
DESK="$HOME/Desktop"
if [ ! -f ".desktop-shortcut" ] && [ -d "$DESK" ]; then
  LINK="$DESK/BR Agent.command"
  if {
       printf '#!/usr/bin/env bash\n'
       printf '# BR Agent — desktop shortcut. Double-click to start it, or to open the panel if it is running.\n'
       printf 'APP_DIR=%q\n' "$PWD"
       printf 'if [ ! -x "$APP_DIR/START.command" ]; then\n'
       printf '  echo "BR Agent is not at $APP_DIR any more (moved or deleted). Run START.command from its new folder."\n'
       printf '  read -r -p "Press Return to close…" _; exit 1\n'
       printf 'fi\n'
       printf 'exec "$APP_DIR/START.command"\n'
     } > "$LINK" 2>/dev/null && chmod +x "$LINK" 2>/dev/null; then
    printf '  ✓ desktop shortcut created: "BR Agent" — double-click it next time\n'
  else
    printf '  ! could not write to the Desktop (permission?) — use START.command instead\n'
  fi
  : > ".desktop-shortcut"
fi

# 4 · warn (do not block) if the Claude Code CLI is missing — the Setup window explains it
if ! command -v claude >/dev/null 2>&1; then
  printf '  ! Claude Code CLI not found yet — the Setup window will walk you through it.\n'
fi

printf '  · opening http://127.0.0.1:%s\n\n' "$PORT"
exec "$VENV/bin/python" app.py "$PORT"
