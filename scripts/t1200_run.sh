#!/bin/sh
# usage: scripts/t1200_run.sh DL REPO   (from the worktree root)
set -u
DL=$1 REPO=$2 OUT=results/t1200/replay
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$OUT"
cp results/t933/plan.md results/t933/plan.sha256 "$OUT"/
for step in gate score beside
do
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t933_run.py "$DL" "$REPO" "$OUT" $step
    echo "$step exit $?"
done
