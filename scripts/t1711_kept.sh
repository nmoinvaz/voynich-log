#!/bin/bash
# usage: t1711_kept.sh DL SCRATCH   (both files, then again under PYTHONHASHSEED 1 and compared)
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
mkdir -p "$2"
for file in IT2a GC2a; do
    PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1711_kept.py "$file" "$1"
    code=$?
    echo "kept $file exit $code"
    [ $code -eq 0 ] || failed=1
    PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1711_kept.py "$file" "$1" --out "$2"
    code=$?
    echo "repeat $file exit $code"
    [ $code -eq 0 ] || failed=1
    cmp "results/t1711/kept_$file.json" "$2/kept_$file.json" && echo "kept_$file.json identical" || failed=1
done
echo "failed: $failed"
exit $failed
