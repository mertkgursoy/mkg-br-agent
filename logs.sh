#!/usr/bin/env bash
# Follow the live log (when running in the background). Ctrl+C to exit.
cd "$(dirname "$0")"
[ -f br-agent.log ] || { echo "br-agent.log not found — run ./start.sh first"; exit 1; }
tail -f br-agent.log
