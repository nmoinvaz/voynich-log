#!/bin/sh
# Usage: t1632_repeat.sh DL STOREDDIR OUTDIR
# Both controls and the score again under PYTHONHASHSEED=1, then cmp against the stored files.
dl=$1 stored=$2 out=$3
here=$(dirname "$0")
for mode in pos neg score; do
    sh "$here/t1632_run.sh" "$mode" "$dl" "$out" "$out/logs" 1 || exit 1
done
status=0
for mode in pos neg score; do
    for name in GC2a ZL3b; do
        if cmp "$stored/${mode}_$name.json" "$out/${mode}_$name.json"; then
            echo "same ${mode}_$name.json"
        else
            status=1
        fi
    done
done
exit $status
