#!/bin/bash
# usage: t1134_run.sh DL
# run from the worktree root
DL="${1:?DL}"
REPO="$HOME/Source/voynich-research"
LOG=results/t1134/run.log
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
: > "$LOG"
step() {
    local name="$1" start=$SECONDS
    shift
    echo "== $name: $*" | sed "s|$DL|\$DL|g; s|$HOME|~|g" >> "$LOG"
    nice -n 10 uv run -q --no-project --with numpy==2.5.5 python -I -B "$@" > "results/t1134/$name.out" 2>&1
    echo "exit $? seconds $((SECONDS - start))" >> "$LOG"
}
ARGS=("$REPO" "$DL/bible" scripts "$DL")
step gate_verify scripts/t929_gate.py "${ARGS[@]}" --verify
step score_verify scripts/t929_score.py "${ARGS[@]}" --verify
step mutate_join scripts/t929_gate.py "${ARGS[@]}" --mutate=join
step gate_replay scripts/t1134_run.py gate "${ARGS[@]}"
step score_replay scripts/t1134_run.py score "${ARGS[@]}"
