#!/bin/bash
# Run T728's unchanged scripts and log each exit code and wall time.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
unset VOYNICH_APPROX
out=results/t1173/replay
log=results/t1173/run.log
mkdir -p "$out"
: > "$log"
py=(nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B)
args=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl")

step() {
    local name=$1 file=$2 start=$SECONDS
    shift 2
    "${py[@]}" "$@" > "$file" 2> "$out/$name.err"
    local code=$?
    echo "$name exit=$code seconds=$((SECONDS - start))" | tee -a "$log"
    [ -s "$out/$name.err" ] || mv "$out/$name.err" "$HOME/.Trash/t1173-$name-$$.err"
}

step control "$out/control.md" scripts/t728_thirds.py "${args[@]}" --control
step tables "$out/tables.md" scripts/t728_thirds.py "${args[@]}"
step control-again "$out/control-again.md" scripts/t728_thirds.py "${args[@]}" --control
step tables-again "$out/tables-again.md" scripts/t728_thirds.py "${args[@]}"
for m in edit comma it page edge; do
    step "mutate-$m" "$out/mutate-$m.out" scripts/t728_thirds.py "${args[@]}" "--mutate=$m"
done
step graph "$out/graph.out" scripts/t1173_graph.py
