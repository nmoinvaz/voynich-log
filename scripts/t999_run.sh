#!/bin/sh
# Usage: t999_run.sh  (from the worktree root) - reruns T384's scripts into results/t999/replay/
set -u
B=$HOME/Source/voynich-log/dl/bible DL=$HOME/Source/voynich-log/dl R=$HOME/Source/voynich-research
OUT=$PWD/results/t999/replay
mkdir -p "$OUT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
run() {
  script=$1 src=$2 out=$3; shift 3
  timeout 900 nice -n 10 uv run -q --no-project --with numpy python -I -B "scripts/$script" "$R" "$B" "$OUT" "$DL" \
    "voynich_20261028/data/$src-n.txt" "$OUT/$out" "$@" > /dev/null
  echo "$script $src $* -> $out exit $?"
}
run t384_fold_side.py ZL3b fold_side_ZL3b.md
run t384_fold_side.py IT2a fold_side_IT2a.md
run t384_memorized.py ZL3b memorized_ZL3b.md
run t384_memorized.py IT2a memorized_IT2a.md
run t384_ring_junction.py ZL3b ring_junction_ZL3b.md
run t384_ring_junction.py ZL3b ring_junction_ZL3b_exploratory.md explore
run t384_ring_junction.py IT2a ring_junction_IT2a.md
timeout 900 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t999_fold_linelevel.py "$R" "$B" \
  voynich_20261028/data/ZL3b-n.txt "$OUT/fold_side_linelevel_ZL3b_failed.md"
echo "t999_fold_linelevel.py ZL3b exit $?"
