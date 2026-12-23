#!/bin/sh
# usage: t1543_run.sh RESEARCH OUT [--t286]
set -e
here=$(cd "$(dirname "$0")" && pwd)
run() { h=$1; shift; env -i HOME="$HOME" PYTHONHASHSEED="$h" nice -n 10 "$HOME/.local/bin/python3.14" -B -P -s "$here/t1543_recount.py" "$@"; }
mkdir -p "$2"
run 0 "$1" "$2" $3 > "$2/report.md"
for h in 0 1 2 3 4; do run "$h" "$1" "$2" --measures $3; done
