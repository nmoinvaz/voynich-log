#!/bin/bash
# usage: t1675_phase.sh PHASE DL   (IT2a and ZL3b side by side; one after the other where ZL3b reads IT2a's control)
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
report() {
    echo "$1 $2 exit $3"
    [ "$3" -eq 0 ] || failed=1
}
run() {
    env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1675.py "$1" "$2" "$3"
}
case $1 in
scores | result)
    for file in IT2a ZL3b; do
        run "$1" "$file" "$2"
        report "$1" "$file" $?
    done
    ;;
*)
    run "$1" IT2a "$2" &
    first=$!
    run "$1" ZL3b "$2" &
    second=$!
    wait "$first"
    report "$1" IT2a $?
    wait "$second"
    report "$1" ZL3b $?
    ;;
esac
exit $failed
