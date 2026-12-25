#!/bin/bash
# T1801 round 2, after check 2: check 3 if check 2 passed, the blind run and check 1. With `repeat`,
# run every round 2 phase again into a scratch folder and byte-compare with results/t1801/round2.
set -u
cd "$(dirname "$0")/.."
kept=results/t1801/round2
if [ "${1:-}" != repeat ]; then
    if [ "$(jq .passed $kept/check2.json)" = true ]; then
        scripts/t1801_run.sh r2check3 $kept
    else
        echo "check 2 failed: check 3 not run"
    fi
    scripts/t1801_run.sh r2blind $kept
    scripts/t1801_run.sh check1 $kept
    exit
fi
again=${TMPDIR:-/tmp}/t1801_again2
mkdir -p "$again"
for phase in r2check2 r2check3 r2blind check1; do
    scripts/t1801_run.sh "$phase" "$again" >/dev/null 2>&1
    echo "t1801_run.sh $phase (repeat): exit $?"
done
bad=0
n=0
for f in $(cd $kept && ls ./*.json ./*.jsonl states/*.txt); do
    n=$((n + 1))
    if ! cmp -s "$kept/$f" "$again/$f"; then
        echo "differs: $f"
        bad=1
    fi
done
echo "compared $n files: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"
exit $bad
