#!/bin/sh
# The size check, then the power forecast.
# Usage: t1759_gates.sh DL OUT SCRATCH
set -eu
here=$(dirname "$0")
PYTHONHASHSEED=0 sh "$here/t1759_run.sh" size "$1" "$2" "$3"
echo "size exit 0"
PYTHONHASHSEED=0 sh "$here/t1759_run.sh" forecast "$1" "$2" "$3"
echo "forecast exit 0"
