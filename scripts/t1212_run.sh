#!/bin/bash
# Run T734's unchanged scripts in a throwaway copy of scripts/ and results/.
# Usage, from anywhere: t1212_run.sh setup|joined|rows|after
cd "$(dirname "$0")/.." || exit 1
repo=$PWD
tree=$repo/results/t1212/tree
out=$repo/results/t1212/replay
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
unset VOYNICH_APPROX
np=(nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B)
py=(nice -n 10 python3.14 -I -B)
args=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible-corpus/bibles" scripts "$HOME/Source/voynich-log/dl")

step() {
    local name=$1 file=$2 start=$SECONDS
    shift 2
    "$@" > "$file" 2> "$out/$name.err"
    local code=$?
    echo "$name exit=$code seconds=$((SECONDS - start))" | tee -a "$repo/results/t1212/run.log"
    [ -s "$out/$name.err" ] || mv "$out/$name.err" "$HOME/.Trash/t1212-$name-$$.err"
}

if [ "$1" = setup ]; then
    [ -e "$tree" ] && { echo "$tree exists"; exit 1; }
    mkdir -p "$tree" "$out/all"
    git archive HEAD -- scripts results ':(exclude)results/t734/all' ':(exclude)results/t734/t734.svg' |
        tar -x -C "$tree" || exit 1
    ln -s "$out/all" "$tree/results/t734/all"
    exit
fi

cd "$tree" || exit 1
case $1 in
joined)
    step archive "$out/archive.md" "${py[@]}" scripts/t734_panel.py control
    step control "$out/control.md" "${np[@]}" scripts/t734_joined.py "${args[@]}" --control
    step tables "$out/tables.md" "${np[@]}" scripts/t734_joined.py "${args[@]}"
    for m in chain mask pair edge; do
        step "mutate-$m" "$out/mutate-$m.out" "${np[@]}" scripts/t734_joined.py "${args[@]}" "--mutate=$m"
    done
    step mutate-archive-control "$out/mutate-archive-control.out" "${py[@]}" scripts/t734_panel.py control --mutate=archive
    ;;
rows)
    step rows "$out/rows.out" "${np[@]}" scripts/t734_rows.py "${args[@]}" all
    ;;
after)
    step panel "$out/panel.md" "${py[@]}" scripts/t734_panel.py all
    for m in archive control; do
        step "mutate-panel-$m" "$out/mutate-panel-$m.out" "${py[@]}" scripts/t734_panel.py all "--mutate=$m"
    done
    cp "$out/control.md" "$out/tables.md" results/t734/ || exit 1
    step graph "$out/graph.out" "${py[@]}" scripts/t734_graph.py
    cp results/t734/t734.svg "$out/t734.svg"
    ;;
*)
    echo "usage: $0 setup|joined|rows|after"
    exit 2
    ;;
esac
