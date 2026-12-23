#!/bin/bash
# usage: t1624_run.sh PHASE DL [OUT]
cd "$(dirname "$0")/.." || exit 1
if [ -n "${3:-}" ]; then
    nice -n 10 python3.14 -I -B scripts/t1624.py "$1" "$2" --out "$3"
else
    nice -n 10 python3.14 -I -B scripts/t1624.py "$1" "$2"
fi
code=$?
echo "$1 exit $code"
exit $code
