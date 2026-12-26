#!/bin/sh
# The problem files under five hash seeds. Usage: sh scripts/t1818_hash.sh SCRATCH
here=$(cd "$(dirname "$0")/.." && pwd)
for k in 0 1 2 3 4; do
    echo "PYTHONHASHSEED=$k"
    PYTHONHASHSEED=$k sh "$here/scripts/t1818_run.sh" "$1" hash || exit 1
done
