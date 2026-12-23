#!/bin/bash
# Runs the given phases for IT2a and GC2a side by side. Usage: t1693_phase.sh DL PHASE...
set -u
dl=$1
shift
cd "$(dirname "$0")/.." || exit 1
run() {
    local name=$1 phase
    shift
    for phase in "$@"; do
        nice -n 10 python3.14 -B -s scripts/t1693.py "$phase" "$name" "$dl"
        local status=$?
        echo "$name $phase exit $status"
        [ "$status" -eq 0 ] || return "$status"
    done
}
run IT2a "$@" &
first=$!
run GC2a "$@" &
second=$!
status=0
wait "$first" || status=1
wait "$second" || status=1
exit "$status"
