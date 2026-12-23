#!/bin/sh
# run from the worktree root
out=results/t1220/replay
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1

old_gaps() {
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t755_old.py \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts \
        "$HOME/Source/voynich-log/dl" "$@"
}

printf 'step\texit\tlast-error-line\n' > "$out/exit.tsv"
log() { printf '%s\t%s\t%s\n' "$1" "$2" "$(tail -n 1 "$out/err.txt")" >> "$out/exit.tsv"; }

old_gaps --control > "$out/gate.md" 2> "$out/err.txt"; log control $?
old_gaps > "$out/tables.md" 2> "$out/err.txt"; log report $?
nice -n 10 python3.14 -I -B scripts/t1220_graph.py 2> "$out/err.txt"; log graph $?
for m in unit cut plant page odds edge freeze; do
    old_gaps --mutate=$m > /dev/null 2> "$out/err.txt"; log "mutate-$m" $?
done
mv "$out/err.txt" "$HOME/.Trash/t1220-err-$$.txt"
