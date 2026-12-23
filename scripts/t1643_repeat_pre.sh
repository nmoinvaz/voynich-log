#!/bin/sh
# Usage: t1643_repeat_pre.sh DL STOREDDIR OUTDIR
# The twin list and power precheck again under PYTHONHASHSEED=1, then cmp against the stored files.
dl=$1 stored=$2 out=$3
here=$(dirname "$0")
mkdir -p "$out"
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s "$here/t1643_twins.py" "$dl" "$out/twins.json" > "$out/twins.log" || exit 1
# the precheck reads the stored twin list, checked first
cmp "$stored/twins.json" "$out/twins.json" || exit 1
echo "same twins.json"
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s "$here/t1643_power.py" "$dl" "$out/power.json" > "$out/power.log" || exit 1
cmp "$stored/power.json" "$out/power.json" || exit 1
echo "same power.json"
