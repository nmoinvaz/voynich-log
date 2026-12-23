#!/bin/bash
# Replays T859's scripts into results/t1195/replay, at most two processes at nice 10.
set -u
cd "$(dirname "$0")/.." || exit 1
OUT=results/t1195/replay
DET=$OUT/det
REPO=$HOME/Source/voynich-research
DL=$HOME/Source/voynich-log/dl
CODES=results/t1195/exit_codes.txt
mkdir -p "$OUT/logs" "$DET" || exit 1
: > "$CODES"
PY=(nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B)
note() { echo "$*" | sed "s|$HOME|~|g" >> "$CODES"; }
run() { # expected code, log name, script arguments
    local want=$1 log=$2; shift 2
    "${PY[@]}" "$@" > "$OUT/logs/$log.log" 2>&1
    local rc=$?
    note "$rc  $log  python -I -B $*"
    [ $rc -eq "$want" ]
}
T() { local want=$1 log=$2 out=$3; shift 3; run "$want" "$log" scripts/t859_surprisal.py "$REPO" "$DL" "$out" "$@"; }
pair() { # two background jobs
    local a b
    wait "$1"; a=$?
    wait "$2"; b=$?
    [ $a -eq 0 ] && [ $b -eq 0 ] || exit 1
}
T 0 reader "$OUT" reader || exit 1
T 0 nullsd "$OUT" nullsd || exit 1
for k in "0 1" "2 3"; do
    set -- $k
    T 0 "gates$1" "$OUT" gates "$1" & p=$!
    T 0 "gates$2" "$OUT" gates "$2" & q=$!
    pair $p $q
done
for k in "0 1" "2 3"; do
    set -- $k
    T 0 "gates_ref$1" "$OUT" gates "$1:ref" & p=$!
    T 0 "gates_ref$2" "$OUT" gates "$2:ref" & q=$!
    pair $p $q
done
for k in "0 1" "2 3"; do
    set -- $k
    T 0 "controls$1" "$OUT" controls "$1/4" & p=$!
    T 0 "controls$2" "$OUT" controls "$2/4" & q=$!
    pair $p $q
done
cp "$OUT/nullsd.csv" "$DET/" || exit 1
T 0 det_controls "$DET" controls 0/4 & p=$!
T 0 det_gates "$DET" gates 0 & q=$!
pair $p $q
cmp "$OUT/controls_part0of4.csv" "$DET/controls_part0of4.csv" || exit 1
cmp "$OUT/gates_IT2a-A.csv" "$DET/gates_IT2a-A.csv" || exit 1
printf '%s\r\n' check,files,result \
    'controls part 0/4 under python -I with random hash seed,controls_part0of4.csv,pass' \
    'gates cell IT2a-A under python -I with random hash seed,gates_IT2a-A.csv,pass' > "$OUT/determinism.csv"
T 0 merge "$OUT" merge || exit 1
T 1 score "$OUT" score || exit 1
run 0 graph scripts/t1195_graph.py || exit 1
