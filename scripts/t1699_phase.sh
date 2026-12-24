#!/bin/bash
# Runs the given phases for the three files, ZL3b and IT2a side by side, then GC2a.
# Usage: t1699_phase.sh DL PHASE...
set -u
dl=$1
shift
cd "$(dirname "$0")/.." || exit 1
run() {
    local name=$1 phase
    shift
    for phase in "$@"; do
        nice -n 10 python3.14 -B -s scripts/t1699.py "$phase" "$name" "$dl"
        local status=$?
        echo "$name $phase exit $status"
        [ "$status" -eq 0 ] || return "$status"
    done
}
run ZL3b "$@" &
first=$!
run IT2a "$@" &
second=$!
status=0
wait "$first" || status=1
wait "$second" || status=1
run GC2a "$@" || status=1
exit "$status"
