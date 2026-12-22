#!/bin/sh
# Replay T667 into results/t993/t667; run from the worktree root.
OUT=results/t993/t667
mkdir -p "$OUT"
: > "$OUT/exit_codes.txt"
PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"
ARGS="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
note() { echo "$1 exit $2" >> "$OUT/exit_codes.txt"; }
$PY scripts/t667_length.py $ARGS > "$OUT/tables.md"; note run $?
diff results/t667/tables.md "$OUT/tables.md" > "$OUT/tables.diff"; note diff-tables $?
$PY scripts/t993_t667_graph.py > "$OUT/graph.md"; note graph $?
diff results/t667/t667.svg "$OUT/t667.svg" > "$OUT/svg.diff"; note diff-svg $?
$PY scripts/t667_length.py $ARGS --controls > "$OUT/controls.md"; note controls $?
for m in variance limit edge split page plant list; do
    $PY scripts/t667_length.py $ARGS --mutate=$m > "$OUT/mutate_$m.md" 2> "$OUT/mutate_$m.err"
    note "mutate=$m" $?
    sed "s#$HOME#~#g" "$OUT/mutate_$m.err" > "$OUT/mutate_$m.tmp" && mv "$OUT/mutate_$m.tmp" "$OUT/mutate_$m.err"
done
$PY scripts/t993_compare.py > "$OUT/compare.txt"; note compare $?
