#!/bin/bash
# Replays T932's committed scripts into results/t1251/replay/. Run from the worktree root.
set -u
ROOT="$PWD"
DL="$HOME/Source/voynich-log/dl"
REPO="$HOME/Source/voynich-research"
OUT="results/t1251/replay"
LOG="$OUT/logs"
mkdir -p "$LOG"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1

py() { nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B "$@"; }
note() { printf '%s\t%s\n' "$1" "$2" >> "$LOG/exit.tsv"; }
scrub() { sed -e "s|$HOME|~|g" "$1" > "$1.tmp" && mv "$1.tmp" "$1"; }

: > "$LOG/exit.tsv"
( py "$ROOT/scripts/t932_run.py" "$DL" "$REPO" "$OUT" gate > "$LOG/gate.out" 2> "$LOG/gate.err"; note gate $? ) &
( py "$ROOT/scripts/t932_posthoc.py" "$DL" "$OUT" > "$LOG/posthoc.out" 2> "$LOG/posthoc.err"; note posthoc $? ) &
wait

# score reads plan.md and plan.sha256 from its output folder.
cp results/t932/plan.md results/t932/plan.sha256 "$OUT/"
if cmp -s results/t932/gate.csv "$OUT/gate.csv"; then
  py "$ROOT/scripts/t932_run.py" "$DL" "$REPO" "$OUT" score > "$LOG/score.out" 2> "$LOG/score.err"; note score $?
else
  note score "not run: gate.csv differs"
fi

for f in "$LOG"/*.out "$LOG"/*.err; do scrub "$f"; done
cat "$LOG/exit.tsv"
