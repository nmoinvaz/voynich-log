#!/bin/sh
# usage: t1591_run.sh SCRIPT OUTDIR
set -eu
run() { nice -n 10 python3.14 -I -B "$@"; }
script=$1
out=$2
run "$script" "$out" real
run "$script" "$out" ctl
run "$script" "$out" t600
run "$script" "$out" plant 0 100 &
first=$!
run "$script" "$out" plant 100 200 &
second=$!
wait "$first"
wait "$second"
