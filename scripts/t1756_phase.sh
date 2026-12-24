#!/bin/sh
# Run the listed steps in order, printing each one's exit code and seconds.
# Usage: t1756_phase.sh DL OUT SCRATCH STEP...
set -eu
dl=$1 out=$2 scratch=$3
shift 3
export PYTHONHASHSEED="${PYTHONHASHSEED:-0}"
for step in "$@"; do
    start=$(date +%s)
    code=0
    sh "$(dirname "$0")/t1756_run.sh" "$step" "$dl" "$out" "$scratch" || code=$?
    echo "$step exit $code, $(($(date +%s) - start)) s, PYTHONHASHSEED=$PYTHONHASHSEED"
    [ "$code" -eq 0 ] || exit "$code"
done
