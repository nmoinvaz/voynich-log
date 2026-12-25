#!/bin/bash
# T1801: build the binary, then one phase of scripts/t1801_run.py. Usage: t1801_run.sh PHASE [OUTDIR]
set -eu
cd "$(dirname "$0")/.."
phase=$1
out=${2:-results/t1801}
work=${TMPDIR:-/tmp}/t1801
mkdir -p "$work" "$out"
(cd gibbs_t1801 && CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release --quiet)
mkdir -p "$out/log"
rc=0
nice -n 10 python3.14 -B -s scripts/t1801_run.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$work" ~/Source/voynich-log/dl "$out" 4 "$phase" >"$out/log/$phase.log" 2>&1 || rc=$?
cat "$out/log/$phase.log"
echo "t1801_run.sh $phase: exit $rc" | tee -a "$out/log/exits.txt"
exit $rc
