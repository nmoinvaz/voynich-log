#!/bin/bash
# Replays T790's scripts into results/t1187/replay, one process at nice 10.
set -u
cd "$(dirname "$0")/.." || exit 1
OUT=results/t1187/replay
DL=$HOME/Source/voynich-log/dl
mkdir -p "$OUT/logs" || exit 1
cp results/t790/plan.md results/t790/plan.sha256 "$OUT/" || exit 1
: > results/t1187/exit_codes.txt
run() { # log name, command
    local log=$1; shift
    nice -n 10 "$@" > "$OUT/logs/$log.log" 2>&1
    local rc=$?
    echo "$rc  $log  $*" | sed "s|$HOME|~|g" >> results/t1187/exit_codes.txt
    [ $rc -eq 0 ] || exit $rc
}
T=(python3.14 -I -B scripts/t790_phrase.py "$DL/ivtff" "$DL" "$OUT")
run selftest "${T[@]}" selftest
for r in ZL3b IT2a; do run "gate_$r" "${T[@]}" gate $r; done
for r in ZL3b IT2a; do run "control_$r" "${T[@]}" control $r; done
run score "${T[@]}" score
run report python3.14 -I -B scripts/t790_report.py "$OUT"
