#!/bin/sh
# Run one mode, backing up the growing output every 10 minutes and posting a note every 30.
# Usage: sh scripts/t1813_run.sh clean|arms REPO LOG
set -eu
cd "$(dirname "$0")/.."
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1813_search.py "$1" "$2" results/t1813 >"$3" 2>&1 &
job=$!
ticks=0
while :; do
    code=0
    wait-arriba pid "$job" --timeout 10m >/dev/null 2>&1 || code=$?
    [ "$code" -eq 3 ] || break
    ticks=$((ticks + 1))
    git add "results/t1813/$1_trials.csv"
    git diff --cached --quiet || git commit -qm "Add partial T1813 $1 trials"
    git push -q || echo "push failed"
    if [ $((ticks % 3)) -eq 0 ]; then
        gh issue comment 1421 --repo nmoinvaz/voynich-log --body "Running $1: $(($(wc -l <"results/t1813/$1_trials.csv") - 1)) trials done, load$(uptime | sed 's/.*load averages*://'), 2 workers, commit $(git rev-parse --short HEAD)." >/dev/null || echo "post failed"
    fi
done
status=0
wait "$job" || status=$?
echo "python exit=$status"
