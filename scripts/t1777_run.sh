#!/bin/sh
# usage: scripts/t1777_run.sh <step> <hash seed> [suffix]; runs scripts/t1777_<step>.py at nice 10 and records its exit code
cd "$(dirname "$0")/.." || exit 1
out=results/t1777
name=$1${3:-}
PYTHONHASHSEED=$2 nice -n 10 python3.14 -B -s "scripts/t1777_$1.py" > "$out/$name.log" 2> "$out/$name.err"
code=$?
echo "$code" > "$out/$name.exit"
exit $code
