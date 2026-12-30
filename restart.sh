#!/usr/bin/env bash
# Restart BR Agent (background). Use after code changes.
# Usage:  ./restart.sh [port]     (default port 8765)
cd "$(dirname "$0")"
PORT="${1:-8765}"
./stop.sh "$PORT" || true
sleep 1
./start.sh "$PORT"
