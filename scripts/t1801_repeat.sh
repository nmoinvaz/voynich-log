#!/bin/bash
# T1801: run every phase again into a scratch folder and byte-compare with results/t1801.
set -u
cd "$(dirname "$0")/.."
again=${TMPDIR:-/tmp}/t1801_again
mkdir -p "$again"
for phase in check1pre dev check2 check1 stuck; do
    scripts/t1801_run.sh "$phase" "$again" >/dev/null 2>&1
    echo "t1801_run.sh $phase (repeat): exit $?"
done
bad=0
n=0
for f in blind.json dev.json dev.md check2.jsonl check1.json stuck.json $(cd results/t1801 && echo states/*.txt); do
    n=$((n + 1))
    if ! cmp -s "results/t1801/$f" "$again/$f"; then
        echo "differs: $f"
        bad=1
    fi
done
echo "compared $n files: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"
exit $bad
