#!/usr/bin/env bash
# bash scripts/t1623_repeat.sh <dl> <scratch> <hash seeds...>
set -eu
cd "$(dirname "$0")/.."
dl=$1
scratch=$2
shift 2
python=${PYTHON:-"py -3.10"}
failed=0
for seed in "$@"; do
    out=$scratch/seed$seed
    mkdir -p "$out"
    for step in pairs control score; do
        PYTHONHASHSEED=$seed T1623_OUT=$out $python -B -s scripts/t1623_run.py "$step" "$dl"
    done
    for file in pairs.json pairs.md control.json control.md score.json score.md; do
        if git show "HEAD:results/t1623/$file" | cmp -s - "$out/$file"; then
            echo "seed $seed $file identical"
        else
            echo "seed $seed $file DIFFERS"
            failed=1
        fi
    done
done
exit $failed
