#!/bin/bash
# Usage: t1559_run.sh DL OUT
set -euo pipefail
dl=$1
out=$2
here=$(cd "$(dirname "$0")" && pwd)
steps="seed cumulative sample percentile shared nearest"

run() { nice -n 10 python3.14 -I -B "$here/t1559_recount.py" "$dl" "$@"; }

run "$out/blind"
run "$out/reviewed" reviewed
for left in $steps; do
    rest=""
    for step in $steps; do
        if [ "$step" != "$left" ]; then rest="$rest $step"; fi
    done
    run "$out/without_$left" $rest
done
python3.14 -I -B "$here/t1559_summary.py" "$out"
python3.14 -I -B "$here/t1559_checks.py" "$(dirname "$here")" "$out"
