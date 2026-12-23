#!/bin/bash
# T657's three run parts, unchanged script, output to results/t1206/replay/.
# Usage: t1206_run.sh DLDIR   (DLDIR holds t458_currier_signatures/repo/RF1b-e.txt)
set -u
dl=$1
wt=$(cd "$(dirname "$0")/.." && pwd)
out=$wt/results/t1206/replay
mkdir -p "$out"
cp "$wt/results/t657/t458_stored.json" "$out/t458_stored.json"
cd "$HOME/Source/voynich-research" || exit 1
for part in controls diagnose counts; do
    start=$SECONDS
    nice -n 10 uv run -q --no-project --with numpy python -I -B "$wt/scripts/t657_rate.py" \
        . "$HOME/Source/voynich-log/dl/bible" "$wt/scripts" "$dl" "$out" "$part" > "$out/$part.log" 2>&1
    code=$?
    echo "$part exit $code $((SECONDS - start))s" | tee -a "$out/exit.log"
done
