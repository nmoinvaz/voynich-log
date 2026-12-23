#!/bin/bash
# Remakes the T1634 outputs and compares them with those in results/t1634/.
# Usage: bash scripts/t1634_repeat.sh DL SCRATCH
set -u
dl=$1
scratch=$2
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/results/t1634
status=0

same() {
    if cmp "$1" "$2"; then
        echo "identical $3"
    else
        echo "differs $3"
        status=1
    fi
}

run() {
    PYTHONHASHSEED=$1 nice -n 10 python3.14 -B -s "$root/scripts/t1634.py" "$2" "$dl" --out "$3" 2>/dev/null
    echo "exit $? $2 seed $1"
}

for seed in 0 1 2 3 4; do
    dir=$scratch/seed$seed
    mkdir -p "$dir"
    run $seed lists "$dir"
    for f in lists.json pages.md pairs.md; do
        same "$out/$f" "$dir/$f" "$f seed $seed"
    done
done

dir=$scratch/control
mkdir -p "$dir"
cp "$out/lists.json" "$dir/lists.json"
run 2 control "$dir"
for f in control.json control.md; do
    same "$out/$f" "$dir/$f" "$f seed 2"
done
exit $status
