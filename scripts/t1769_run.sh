#!/bin/sh
# t1769_run.sh MODE OUTDIR [HASHSEED]: run one step, log stderr and the exit code with the home folder written as ~
mkdir -p "$2"
cd "$(dirname "$0")/.." || exit 1
PYTHONHASHSEED="${3:-0}" nice -n 10 python3.14 -B -s scripts/t1769.py "$1" "$2" > /dev/null 2> "$2/$1.err"
code=$?
sed -i '' "s|$HOME|~|g" "$2/$1.err"
echo "t1769.py $1 PYTHONHASHSEED=${3:-0} exit $code" > "$2/$1.exit"
exit $code
