#!/bin/bash
# T821: T389's panel through t821_wrap.py. Usage: t821_t389.sh ARM
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0 PYTHONNOUSERSITE=1
ARM=$1; map=id; [ "$ARM" = it2a ] && map=it2a
R=$HOME/Source/voynich-research; B=$HOME/Source/voynich-log/dl/bible; D=$HOME/Source/voynich-log/dl
O=results/t821/t389/$ARM; mkdir -p "$O"
PY="uv run --no-project --with numpy python -B -P"
panel() { # NAME STAGE TEXTS
  nice -n 10 $PY scripts/t821_wrap.py $map "$D" "$O" scripts/t389_panel.py "$R" "$B" scripts "$D" "$O/$1.jsonl" "$2" all "$3" > "$O/$1.log" 2>&1
  echo "$1 exit $?" >> "$O/steps.log"
}
panel stage1_a 1 "$(cat scripts/t821_t389_stage1_a.txt)"
panel stage1_b 1 "$(cat scripts/t821_t389_stage1_b.txt)"
panel stage2_a 2 "$(cat scripts/t821_t389_stage2_a.txt)"
panel stage2_b 2 "$(cat scripts/t821_t389_stage2_b.txt)"
nice -n 10 python3 -B scripts/t389_report.py "$O" "$O"/stage1_a.jsonl "$O"/stage1_b.jsonl "$O"/stage2_a.jsonl "$O"/stage2_b.jsonl > "$O/report.log" 2>&1
echo "report exit $?" >> "$O/steps.log"
