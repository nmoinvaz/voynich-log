#!/bin/bash
# Remakes the T1655 outputs and compares them with those in results/t1655/.
# Usage: bash scripts/t1655_repeat.sh DL SCRATCH [score|control]
set -u
dl=$1
scratch=$2
what=${3:-score}
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/results/t1655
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
    PYTHONHASHSEED=$1 nice -n 10 python3.14 -B -s "$root/scripts/t1655.py" "$2" "$dl" --out "$3" 2>/dev/null
    code=$?
    echo "exit $code $2 seed $1"
    [ $code -eq 0 ] || status=1
}

if [ "$what" = control ]; then
    dir=$scratch/control
    mkdir -p "$dir"
    run 2 control "$dir"
    for f in control.json control.md; do
        same "$out/$f" "$dir/$f" "$f seed 2"
    done
    exit $status
fi

dir=$scratch/again
mkdir -p "$dir"
cp "$out/control.json" "$dir/control.json"
PYTHONHASHSEED=0 nice -n 10 python3.14 -I -B "$root/scripts/t1655.py" score "$dl" --out "$dir"
echo "exit $? score second run"
for f in score.json score.md; do
    same "$out/$f" "$dir/$f" "$f second run"
done

for seed in 0 1 2 3 4; do
    dir=$scratch/seed$seed
    mkdir -p "$dir"
    cp "$out/control.json" "$dir/control.json"
    run $seed score "$dir"
    for f in score.json score.md; do
        same "$out/$f" "$dir/$f" "$f seed $seed"
    done
done
exit $status
