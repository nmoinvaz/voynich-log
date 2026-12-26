#!/usr/bin/env bash
# Compares the first run with scripts/t1832_repeat.sh byte for byte, then regenerates the forecast and graph.
od=results/t1832
fail=0
n=0
for f in "$od"/{tune,a,b,c}/states/*.json "$od"/truth.json "$od"/null.json "$od"/control.json; do
    n=$((n + 1))
    other="$od/repeat/${f#"$od"/}"
    [ "$f" = "$od/control.json" ] || [ -e "$other" ] || { echo "missing $other"; fail=1; continue; }
    cmp "$f" "$other" || fail=1
done
echo "compared $n files, exit $fail"
sum() { shasum -a 256 results/t1832_forecast.md $od/t1832.svg; }
python3.14 -B -s scripts/t1832_report.py > /dev/null
echo "report exit $?"
first=$(sum)
python3.14 -B -s scripts/t1832_report.py > /dev/null
echo "report again exit $?"
[ "$first" = "$(sum)" ] && echo "report byte-identical" || { echo "report differs"; fail=1; }
exit $fail
