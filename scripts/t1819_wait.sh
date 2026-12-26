#!/bin/sh
# Wait for the run, checking the written trials every 10 minutes.
# Usage: sh scripts/t1819_wait.sh PID TRIALS
cd "$(dirname "$0")/.."
while :; do
    code=0
    wait-arriba pid "$1" --timeout 10m >/dev/null 2>&1 || code=$?
    python3.14 -B -s scripts/t1819_check.py "$2" || exit 1
    [ "$code" -eq 3 ] || exit "$code"
done
