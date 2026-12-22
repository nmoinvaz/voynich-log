#!/bin/bash
# Usage: t774_run.sh fixture|gate|score|report [OUTDIR] [--mutate=NAME]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t774}
mkdir -p "$out"

run() {
  nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t774_jump.py" \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$here" "$HOME/Source/voynich-log/dl" "$out" "$@"
}

case $cmd in
  gate | score)
    run "$cmd" ZL3b &
    first=$!
    run "$cmd" IT2a &
    second=$!
    wait $first
    wait $second
    ;;
  *) run "$cmd" ${3:+"$3"} ;;
esac
