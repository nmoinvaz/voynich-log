#!/bin/bash
# T821: T389 stage 2b and the report, after dl/regimen arrived. Usage: t821_t389b.sh ARM
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0 PYTHONNOUSERSITE=1
ARM=$1; map=id; [ "$ARM" = it2a ] && map=it2a
R=$HOME/Source/voynich-research; B=$HOME/Source/voynich-log/dl/bible; D=$HOME/Source/voynich-log/dl
O=results/t821/t389/$ARM
PY="uv run --no-project --with numpy python -B -P"
nice -n 10 $PY scripts/t821_wrap.py $map "$D" "$O" scripts/t389_panel.py "$R" "$B" scripts "$D" "$O/stage2_b.jsonl" 2 all "$(cat scripts/t821_t389_stage2_b.txt)" > "$O/stage2_b.log" 2>&1
echo "stage2_b exit $? (rerun after dl/regimen)" >> "$O/steps.log"
nice -n 10 python3 -B scripts/t389_report.py "$O" "$O"/stage1_a.jsonl "$O"/stage1_b.jsonl "$O"/stage2_a.jsonl "$O"/stage2_b.jsonl > "$O/report.log" 2>&1
echo "report exit $? (rerun)" >> "$O/steps.log"
