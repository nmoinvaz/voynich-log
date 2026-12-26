#!/bin/bash
# T1831: scores a phase again, plain and with PYTHONHASHSEED 0..4, two at a time, and byte-compares with results/t1831.
# Usage: t1831_repeat.sh PHASE   (controls, manuscript or confirm)
cd "$(dirname "$0")/.." || exit 1
phase=$1
dl=$HOME/Source/voynich-log/dl
case $phase in
    controls) files="controls.csv decoys.csv power.csv checks_controls.json" ;;
    manuscript) files="manuscript.csv screen.json checks_manuscript.json" ;;
    confirm) files="confirm.csv verdict.json checks_confirm.json" ;;
    *) echo "unknown phase" >&2; exit 2 ;;
esac

one() {
    out=$dl/t1831_runs/repeat/$phase/$1
    mkdir -p "$out"
    if [ "$1" = again ]; then
        nice -n 10 python3.14 -B -s scripts/t1831_score.py "$phase" --dl "$dl" --out "$out" > "$out/log"
    else
        PYTHONHASHSEED=${1#h} nice -n 10 python3.14 -B -s scripts/t1831_score.py "$phase" --dl "$dl" --out "$out" > "$out/log"
    fi
    code=$?
    same=0
    for f in $files; do cmp -s "results/t1831/$f" "$out/$f" || { same=1; echo "$1: $f differs"; }; done
    echo "$phase $1: exit $code, $([ $same = 0 ] && echo identical || echo different)"
    return $((code + same))
}

status=0
for pair in "again h0" "h1 h2" "h3 h4"; do
    read -r a b <<< "$pair"
    one "$a" & first=$!
    one "$b" & second=$!
    wait $first || status=1
    wait $second || status=1
done
exit $status
