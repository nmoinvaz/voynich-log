#!/usr/bin/env bash
# Make every T1713 result again under another hash seed and compare bytes. Usage: t1713_repeat.sh DL OUT
set -u -o pipefail
cd "$(dirname "$0")/.." || exit 1
dl=$1 out=$2
export PYTHONHASHSEED=1
mkdir -p "$out"
status=0
py -3.10 -B -s scripts/t1713_premise.py "$dl" | tr -d '\r' > "$out/premise.json" || status=1
for phase in calibration forecast control score; do
    bash scripts/t1713_phase.sh "$phase" "$dl" "$out" || status=1
done
py -3.10 -B -s scripts/t1713_crosscheck.py | tr -d '\r' > "$out/crosscheck.json" || status=1
for file in results/t1713/*.json; do
    if cmp "$file" "$out/$(basename "$file")"; then
        echo "same $(basename "$file")"
    else
        echo "DIFFERS $(basename "$file")"
        status=1
    fi
done
exit "$status"
