#!/bin/bash
# usage: t1796_run.sh gate|score
# Runs the step under PYTHONHASHSEED 0 and 1 and compares the outputs byte for byte.
cd "$(dirname "$0")/.." || exit 1
step=$1
out=results/t1796
keep=$(mktemp -d) || exit 1
mkdir -p "$out"
: > "$out/$step.exit"

for seed in 0 1; do
    env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s "scripts/t1796_$step.py" > "$out/$step.log" 2> "$out/$step.err"
    rc=$?
    gsed -i -e "s#$HOME#~#g" "$out/$step.log" "$out/$step.err"
    echo "seed $seed: env PYTHONHASHSEED=$seed python3.14 -B -s scripts/t1796_$step.py, exit $rc" | tee -a "$out/$step.exit"
    [ "$rc" -eq 0 ] || exit "$rc"
    if [ "$seed" -eq 0 ]; then
        cp "$out/$step.json" "$out/$step.md" "$keep/" || exit 1
    else
        cmp "$out/$step.json" "$keep/$step.json" && cmp "$out/$step.md" "$keep/$step.md"
        same=$?
        echo "cmp seed 0 vs seed 1, json and md: exit $same" | tee -a "$out/$step.exit"
        exit "$same"
    fi
done
