#!/bin/bash
# Usage, from the worktree root: scripts/t1167_run.sh  (needs dl/t457_topic/repo, see results/t1167/plan.md)
WT=$(pwd)
DATA=$HOME/Source/voynich-research/voynich_20261028/data
MAP=$WT/dl/t457_topic/repo
OUT=$WT/results/t1167/replay
LOG=$WT/results/t1167/run.log
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=(uv run -q --no-project --python 3.10 --with 'scikit-learn<1.2' --with 'numpy<2' --with 'scipy==1.10.1' python -I -B)
mkdir -p "$OUT"
: > "$LOG"

run() {
  local name=$1 start=$SECONDS
  shift
  echo "== $name" >> "$LOG"
  nice -n 10 "$@" >> "$LOG" 2>&1
  local code=$?
  echo "== $name exit $code, $((SECONDS - start)) s" | tee -a "$LOG"
}

t656() {
  local script=$1
  shift
  run "$script $*" "${PY[@]}" "$WT/scripts/$script.py" "$WT/scripts" "$DATA" "$MAP" "$WT/results/t457" "$OUT" "$@"
}

t656 t656_counts
t656 t656_controls c1
t656 t656_controls c2 0 19
t656 t656_controls c3 0 19
t656 t656_controls c4 0 19
for range in '0 49' '50 199' '200 349' '350 499'; do
  t656 t656_falsepos $range
done
t656 t656_texts
echo "== t656_graph table" >> "$LOG"
nice -n 10 python3.14 -I -B "$WT/scripts/t656_graph.py" "$OUT" > "$WT/results/t1167/graph_table.md"
echo "== t656_graph exit $?" | tee -a "$LOG"
