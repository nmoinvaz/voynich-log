#!/usr/bin/env bash
# The repeat against the first run, then the report again against itself.
cd results/t1807 || exit 1
n=0
bad=0
for f in states/*.json control.json committed.json null.json; do
    n=$((n + 1))
    cmp -s "$f" "repeat/$f" || { echo "differs: $f"; bad=$((bad + 1)); }
done
echo "$n files, $bad differ"
cd ../.. || exit 1
before=$(shasum -a 256 results/t1807_forecast.md results/t1807/t1807.svg)
nice -n 10 python3.14 -B -s scripts/t1807_report.py > /dev/null
echo "report exit $?"
after=$(shasum -a 256 results/t1807_forecast.md results/t1807/t1807.svg)
[ "$before" = "$after" ] && echo "report and graph byte-identical" || { echo "report or graph differs"; bad=$((bad + 1)); }
exit $((bad > 0))
