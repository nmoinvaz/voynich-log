#!/bin/bash
# T1810: build every problem file under PYTHONHASHSEED 0 to 4 and compare the digests. Usage: t1810_hashseeds.sh WORK
set -eu
cd "$(dirname "$0")/.."
work=$1
out=results/t1810
for k in 0 1 2 3 4; do
    HASHSEED=$k scripts/t1810_run.sh problems "$work" "$work/seed$k" >/dev/null
done
for k in 1 2 3 4; do
    cmp "$work/seed0/log/problems.log" "$work/seed$k/log/problems.log"
done
cp "$work/seed0/log/problems.log" "$out/problems.json"
echo "problem files identical under PYTHONHASHSEED 0 to 4" | tee "$out/log/hashseeds.log"
