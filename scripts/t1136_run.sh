#!/bin/sh
# T1136: run T392's two scripts unchanged into results/t1136/replay/.
set -u
cd "$(dirname "$0")/.." || exit 1
REPO="$HOME/Source/voynich-research"
BIB="$HOME/Source/voynich-log/dl/bible-corpus/bibles"
DL="$HOME/Source/voynich-log/dl"
WORK="${TMPDIR:-/tmp}/t1136_work"
OUT=results/t1136/replay
mkdir -p "$OUT" "$WORK"

run() {
    script=$1 md=$2 log=$3
    start=$(date +%s)
    nice -n 10 python3.14 -I -B "scripts/$script" "$REPO" "$BIB" "$WORK" "$DL" "$OUT/$md" > "$OUT/$log" 2>&1
    code=$?
    echo "exit $code" >> "$OUT/$log"
    echo "$script exit $code, $(($(date +%s) - start)) s"
}

run t392_cv_language.py t392.md run.log
run t392_explore.py t392_explore.md explore.log
