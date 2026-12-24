#!/bin/sh
# Make the steps again under another hash seed and compare them byte for byte.
# Usage: t1764_repeat.sh DL OUT SCRATCH STEP...
set -eu
dl=$1 out=$2 scratch=$3
shift 3
run=$(dirname "$0")/t1764_run.sh
again=$scratch/again
mkdir -p "$again"
for step in "$@"; do
    PYTHONHASHSEED=1 sh "$run" "$step" "$dl" "$again" "$scratch/again-parts"
    cmp "$out/$step.json" "$again/$step.json"
    echo "$step: identical"
done
