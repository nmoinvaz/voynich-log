#!/bin/bash
# Usage: t765_run.sh fixture|gate|score|report [OUTDIR] [--mutate=NAME]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t765}
mkdir -p "$out"

run() {
  nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t765_len.py" \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$HOME/Source/voynich-log/dl" "$@"
}

case $cmd in
  gate | score)
    run "$cmd" "$out" ZL3b &
    first=$!
    run "$cmd" "$out" IT2a &
    second=$!
    wait $first
    wait $second
    ;;
  *) run "$cmd" "$out" ${3:+"$3"} ;;
esac
