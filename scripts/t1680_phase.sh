#!/bin/bash
# usage: t1680_phase.sh PHASE DL [--count-order]
# IT2a and ZL3b side by side; one after the other where ZL3b reads IT2a's control.
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2
shift 2
failed=0
report() {
    echo "$phase $1 exit $2"
    [ "$2" -eq 0 ] || failed=1
}
run() {
    env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1680.py "$phase" "$1" "$dl" "${@:2}"
}
case $phase in
scores | result)
    for file in IT2a ZL3b; do
        run "$file" "$@"
        report "$file" $?
    done
    ;;
*)
    run IT2a "$@" &
    first=$!
    run ZL3b "$@" &
    second=$!
    wait "$first"
    report IT2a $?
    wait "$second"
    report ZL3b $?
    ;;
esac
exit $failed
