#!/bin/bash
# Run T757's unchanged scripts in a throwaway copy of scripts/ and results/.
# Usage: t1224_run.sh setup TREE OUT | gate|full|shared|after TREE OUT
repo=$(cd "$(dirname "$0")/.." && pwd)
step=$1 tree=$2 out=$3
[ -n "$tree" ] && [ -n "$out" ] || { echo "usage: $0 setup|gate|full|shared|after TREE OUT"; exit 2; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
unset VOYNICH_APPROX
np=(nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B)
py=(nice -n 10 python3.14 -I -B)
args=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible-corpus/bibles" scripts "$repo/results/t1224/dl")
root=$tree/results/t757

run() {
    local name=$1 file=$2 start=$SECONDS
    shift 2
    "$@" > "$file" 2> "$out/logs/$name.err"
    local code=$?
    echo "$name exit=$code seconds=$((SECONDS - start))" | tee -a "$out/logs/run.log"
    [ -s "$out/logs/$name.err" ] || mv "$out/logs/$name.err" "$HOME/.Trash/t1224-$name-$$.err"
}

if [ "$step" = setup ]; then
    [ -e "$tree" ] && { echo "$tree exists"; exit 1; }
    mkdir -p "$tree" "$out/full" "$out/shared" "$out/logs" || exit 1
    git -C "$repo" archive HEAD -- scripts results ':(exclude)results/t757/full' ':(exclude)results/t757/shared' \
        ':(exclude)results/t757/end-*.json' ':(exclude)results/t757/coverage.md' ':(exclude)results/t757/ending.md' \
        ':(exclude)results/t757/panel.md' ':(exclude)results/t757/split.md' ':(exclude)results/t757/t757.svg' |
        tar -x -C "$tree" || exit 1
    out=$(cd "$out" && pwd)
    ln -s "$out/full" "$root/full"
    ln -s "$out/shared" "$root/shared"
    cp "$repo/results/t757/.gitignore" "$out/.gitignore"
    find "$repo/results/t757" -type f -size +100k | sed "s|$repo/results/t757/||" >> "$out/.gitignore"
    exit
fi

out=$(cd "$out" && pwd) || exit 1
tree=$(cd "$tree" && pwd) || exit 1
root=$tree/results/t757
cd "$tree" || exit 1
case $step in
gate)
    run control "$out/control.md" "${np[@]}" scripts/t734_joined.py "${args[@]}" --control
    run inventory "$out/inventory.md" "${np[@]}" scripts/t757_input.py "${args[@]}"
    run coverage "$out/coverage.md" "${np[@]}" scripts/t757_coverage.py "${args[@]}"
    ;;
full | shared)
    run "rows-$step" "$out/logs/rows-$step.out" "${np[@]}" scripts/t757_rows.py "${args[@]}" "$step" "${@:4}"
    ;;
after)
    run split "$out/split.md" "${np[@]}" scripts/t757_split.py "${args[@]}"
    run end "$out/logs/end.out" "${np[@]}" scripts/t757_end.py "${args[@]}"
    cp "$root"/end-*.json "$out/"
    run end-report "$out/ending.md" "${np[@]}" scripts/t757_end.py "${args[@]}" report
    run panel "$out/panel.md" "${py[@]}" scripts/t757_panel.py
    cp "$out/ending.md" "$out/panel.md" "$root/"
    run graph "$out/logs/graph.out" "${py[@]}" scripts/t757_graph.py
    cp "$root/t757.svg" "$out/t757.svg"
    for m in archive cut mask chain pair edge; do
        run "mutate-input-$m" "$out/logs/mutate-input-$m.out" "${np[@]}" scripts/t757_input.py "${args[@]}" "--mutate=$m"
    done
    run mutate-coverage-record "$out/logs/mutate-coverage.out" "${np[@]}" scripts/t757_coverage.py "${args[@]}" --mutate=record
    run mutate-rows-input "$out/logs/mutate-rows.out" "${np[@]}" scripts/t757_rows.py "${args[@]}" full --mutate=input
    run mutate-end-pair "$out/logs/mutate-end.out" "${np[@]}" scripts/t757_end.py "${args[@]}" report --mutate=pair
    for m in rule control plant; do
        run "mutate-panel-$m" "$out/logs/mutate-panel-$m.out" "${py[@]}" scripts/t757_panel.py "--mutate=$m"
    done
    run mutate-split-seed "$out/logs/mutate-split.out" "${np[@]}" scripts/t757_split.py "${args[@]}" --mutate=seed
    ;;
*)
    echo "unknown step $step"
    exit 2
    ;;
esac
