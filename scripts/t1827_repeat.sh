#!/bin/sh
# Scores T1827 once, then again under PYTHONHASHSEED 0 to 4, and compares every output byte for byte.
set -eu
W=$(cd "$(dirname "$0")/.." && pwd)
KEEP=$HOME/Source/voynich-log/dl/t1827_stage/first
OUT="rates.csv machines.csv checks.json jobs.csv shards.csv shards_idle.csv rates.svg"
score() {
    for s in "t1827_checks.py compare" t1827_shards.py t1827_graph.py; do
        # shellcheck disable=SC2086
        env "$@" nice -n 10 python3.14 -B -s $W/scripts/$s > /dev/null
    done
}
score
mkdir -p "$KEEP"
for f in $OUT; do cp "$W/results/t1827/$f" "$KEEP/$f"; done
bad=0
for k in 0 1 2 3 4; do
    score PYTHONHASHSEED=$k
    same=0
    for f in $OUT; do
        if cmp -s "$KEEP/$f" "$W/results/t1827/$f"; then same=$((same + 1)); else echo "PYTHONHASHSEED=$k: $f differs"; bad=1; fi
    done
    echo "PYTHONHASHSEED=$k: $same files identical"
done
exit $bad
