#!/bin/sh
# Run one mode, backing up the growing output every 10 minutes and posting a note every 30.
# Usage: sh scripts/t1819_run.sh clean|arms REPO LOG [SEED OUT]
# With another OUT the output is not committed.
set -eu
cd "$(dirname "$0")/.."
seed=${4:-0}
out=${5:-results/t1819}
PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1819_search.py "$1" "$2" "$out" >"$3" 2>&1 &
job=$!
ticks=0
while :; do
    code=0
    wait-arriba pid "$job" --timeout 10m >/dev/null 2>&1 || code=$?
    [ "$code" -eq 3 ] || break
    ticks=$((ticks + 1))
    if [ "$out" = results/t1819 ]; then
        git add "$out/$1_trials.csv"
        git diff --cached --quiet || git commit -qm "Add partial T1819 $1 trials"
        git push -q || echo "push failed"
    fi
    if [ $((ticks % 3)) -eq 0 ]; then
        gh issue comment 1427 --repo nmoinvaz/voynich-log --body "Running $1, hash seed $seed: $(($(wc -l <"$out/$1_trials.csv") - 1)) trials done, load$(uptime | sed 's/.*load averages*://'), 2 workers, commit $(git rev-parse --short HEAD)." >/dev/null || echo "post failed"
    fi
done
status=0
wait "$job" || status=$?
echo "python exit=$status"
