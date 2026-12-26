#!/bin/bash
# T1810: solve everything again in an empty work directory, under PYTHONHASHSEED 1, and compare every output byte for byte.
# Usage: t1810_rerun.sh WORK1 WORK2
set -euo pipefail
cd "$(dirname "$0")/.."
first=$1
work=$2
out=results/t1810
for phase in controls rates rest report; do
    HASHSEED=1 scripts/t1810_run.sh "$phase" "$work" "$work/out" >/dev/null
done
{
    for f in controls.json rates.json runs.jsonl summary.json $(cd "$out" && echo states/*.txt); do
        cmp "$out/$f" "$work/out/$f"
        echo "identical: $f"
    done
    diff -r "$first/reports" "$work/reports"
    echo "identical: $(ls "$work"/reports/*/*.txt | wc -l | tr -d ' ') solver reports"
} | tee "$out/log/rerun.log"
