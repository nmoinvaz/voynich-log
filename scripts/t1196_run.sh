#!/bin/bash
# Run from the worktree root.
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
OUT=results/t1196/replay
MUT=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
PY=(nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B)
ARGS=("$REPO" "$DATA/bible" scripts "$DATA")
: > $OUT/exits.txt

step() {
    local name=$1 start=$SECONDS
    shift
    "${PY[@]}" "$@" > "$OUT/$name.log" 2>&1
    echo "$name exit=$? seconds=$((SECONDS - start))" >> $OUT/exits.txt
    sed -i '' -e "s|$PWD|.|g" -e "s|$HOME|~|g" "$OUT/$name.log"
}

step gate scripts/t1196_run.py gate $OUT "${ARGS[@]}"
step score scripts/t1196_run.py score $OUT "${ARGS[@]}"
step gate_verify_old scripts/t899_gate.py "${ARGS[@]}" --verify
step score_verify_old scripts/t899_score.py "${ARGS[@]}" --verify
step mutate_index scripts/t1196_run.py gate "$MUT" "${ARGS[@]}" --mutate=index
echo "mutate_index files written=$(ls "$MUT" | wc -l | tr -d ' ')" >> $OUT/exits.txt
cat $OUT/exits.txt
