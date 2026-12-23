#!/bin/sh
# Replays T753's committed scripts into results/t1219/replay/
cd "$(dirname "$0")/.." || exit 1
OUT=results/t1219/replay
mkdir -p "$OUT"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py() { nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B "$@"; }
data="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
: > "$OUT/exits.txt"
note() { echo "$1 exit=$2" >> "$OUT/exits.txt"; }

py scripts/t753_gaps.py $data gate > "$OUT/gate.md"; note gate $?
py scripts/t753_gaps.py $data score > "$OUT/tables.md"; note score $?
sh scripts/t1219_graph.sh; note graph $?
py scripts/t749_gaps.py $data --control > "$OUT/t749_control.md"; note t749_control $?
py scripts/t749_gaps.py $data > "$OUT/t749_tables.md"; note t749_score $?

: > "$OUT/mutations.txt"
for m in length source tie local page mass gate; do
    err=$(py scripts/t753_gaps.py $data score --mutate=$m 2>&1 >/dev/null)
    note "mutate=$m" $?
    printf '%s: %s\n' "$m" "$(printf '%s\n' "$err" | tail -1)" >> "$OUT/mutations.txt"
done
