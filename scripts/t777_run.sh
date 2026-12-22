#!/bin/bash
# Usage: t777_run.sh fixture|gate|report [OUTDIR]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1
out=${2:-$here/../results/t777}
mkdir -p "$out"

run() {
  nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$here/t777_junction.py" \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$here" "$HOME/Source/voynich-log/dl" "$out" "$@"
}

case $cmd in
  gate)
    run gate ZL3b &
    first=$!
    run gate IT2a &
    second=$!
    wait $first
    wait $second
    ;;
  *) run "$cmd" ;;
esac
