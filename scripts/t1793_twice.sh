#!/bin/sh
# usage: scripts/t1793_twice.sh <step>; runs the step with hash seeds 0 and 1 and compares the .json and .md outputs
cd "$(dirname "$0")/.." || exit 1
out=results/t1793
first=$(mktemp -d) || exit 1
sh scripts/t1793_run.sh "$1" 0 || exit 1
cp "$out/$1.json" "$out/$1.md" "$first/" || exit 1
sh scripts/t1793_run.sh "$1" 1 2 || exit 1
cmp "$out/$1.json" "$first/$1.json" && cmp "$out/$1.md" "$first/$1.md"
code=$?
echo "$code" > "$out/$1.cmp"
exit $code
