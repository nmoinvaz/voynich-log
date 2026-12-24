#!/usr/bin/env bash
# bash scripts/t1638_repeat.sh <dl> <scratch> <hash seeds...>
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
    for step in power negative score; do
        if [ "$step" = negative ] && ! grep -q '"gate": "passed"' "$out/power.json"; then
            continue
        fi
        PYTHONHASHSEED=$seed T1638_OUT=$out $python -B -s scripts/t1638_run.py "$step" "$dl"
    done
    for path in $(git ls-files 'results/t1638/*.json' 'results/t1638/power.md' \
            'results/t1638/negative.md' 'results/t1638/score.md'); do
        file=${path##*/}
        if git show "HEAD:$path" | cmp -s - "$out/$file"; then
            echo "seed $seed $file identical"
        else
            echo "seed $seed $file DIFFERS"
            failed=1
        fi
    done
done
exit $failed
