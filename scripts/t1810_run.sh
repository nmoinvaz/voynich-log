#!/bin/bash
# T1810: build the binary, then one phase of scripts/t1810_run.py.
# Usage: t1810_run.sh PHASE WORK [OUTDIR]; HASHSEED sets PYTHONHASHSEED (default 0).
set -eu
cd "$(dirname "$0")/.."
phase=$1
work=$2
out=${3:-results/t1810}
mkdir -p "$work" "$out/log"
(cd gibbs_t1801 && CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release --quiet)
rc=0
PYTHONHASHSEED=${HASHSEED:-0} nice -n 10 python3.14 -B -s scripts/t1810_run.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$work" ~/Source/voynich-log/dl "$out" 4 "$phase" >"$out/log/$phase.log" 2>&1 || rc=$?
# Tracebacks name files by their full path.
sed -i '' "s|$HOME/|~/|g" "$out/log/$phase.log"
tail -n 40 "$out/log/$phase.log"
echo "t1810_run.sh $phase: exit $rc" | tee -a "$out/log/exits.txt"
exit $rc
