#!/bin/bash
# usage: t1787_run.sh gate|score
# Runs the step under PYTHONHASHSEED 0 and 1 and compares the outputs byte for byte.
cd "$(dirname "$0")/.." || exit 1
step=$1
out=results/t1787
keep=$(mktemp -d) || exit 1
mkdir -p "$out"
: > "$out/$step.exit"

scrub() {
    local win
    win=$(cygpath -m "$HOME")
    sed -i -e 's/\r$//' -e "s#$HOME#~#g" -e "s#$win#~#g" -e "s#${win//\//\\\\}#~#g" "$@"
}

for seed in 0 1; do
    env PYTHONHASHSEED=$seed python -B -s "scripts/t1787_$step.py" > "$out/$step.log" 2> "$out/$step.err"
    rc=$?
    scrub "$out/$step.log" "$out/$step.err"
    echo "seed $seed: python -B -s scripts/t1787_$step.py, exit $rc" | tee -a "$out/$step.exit"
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
