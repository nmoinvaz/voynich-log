#!/bin/sh
# Usage: t1651_repeat.sh DL STOREDDIR OUTDIR
# Every stage again under PYTHONHASHSEED=1, then cmp against the stored files.
dl=$1 stored=$2 out=$3
here=$(dirname "$0")
mkdir -p "$out"
for stage in counts forecast control score; do
    env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s "$here/t1651_run.py" "$stage" "$dl" "$out" > "$out/$stage.log" 2>&1
    code=$?
    echo "$stage exit $code"
    [ $code -eq 0 ] || exit 1
done
status=0
for stage in counts forecast control score; do
    if cmp "$stored/$stage.json" "$out/$stage.json"; then
        echo "same $stage.json"
    else
        status=1
    fi
done
exit $status
