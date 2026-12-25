#!/bin/bash
# T1812: one phase of scripts/t1812_run.py. Usage: t1812_run.sh PHASE [OUTDIR]; build gibbs_t1812 first.
set -u
cd "$(dirname "$0")/.."
phase=$1
out=${2:-results/t1812}
work=${TMPDIR:-/tmp}/t1812$([ "$out" = results/t1812 ] || echo _again)
mkdir -p "$out/log"
PYTHONHASHSEED=${PYTHONHASHSEED:-0} nice -n 10 python3.14 -B -s scripts/t1812_run.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$work" ~/Source/voynich-log/dl "$out" "$phase" 2>&1 | sed "s|$HOME|~|g" | tee "$out/log/$phase.log"
rc=${PIPESTATUS[0]}
echo "t1812_run.sh $phase $([ "$out" = results/t1812 ] || echo "(repeat)"): exit $rc" | tee -a results/t1812/log/exits.txt
exit $rc
