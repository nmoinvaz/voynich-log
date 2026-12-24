#!/bin/bash
# usage: t1788_run.sh gate|score
# Checks the corpus hashes, runs the step under PYTHONHASHSEED 0 and 1 and compares byte for byte.
cd "$(dirname "$0")/.." || exit 1
step=$1
out=results/t1788
mkdir -p "$out"
(cd "$HOME/Source/voynich-log/dl/t1762_nuremberg" &&
    [ "$(shasum -a 256 SHA256SUMS | cut -c1-64)" = ff641b11ce684e06c899393a3b87bb873a03201ccbdba94cebd333e888b355f2 ] &&
    shasum -a 256 -c SHA256SUMS > /dev/null)
rc=$?
echo "corpus hashes: exit $rc" > "$out/$step.exit"
[ "$rc" -eq 0 ] || exit "$rc"
keep=$(mktemp -d) || exit 1
for seed in 0 1; do
    env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s "scripts/t1788_$step.py" > "$out/$step.log" 2> "$out/$step.err"
    rc=$?
    sed -i '' "s#$HOME#~#g" "$out/$step.log" "$out/$step.err"
    echo "seed $seed: env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1788_$step.py, exit $rc" >> "$out/$step.exit"
    [ "$rc" -eq 0 ] || exit "$rc"
    if [ "$seed" -eq 0 ]; then
        cp "$out/$step.json" "$out/$step.md" "$keep/" || exit 1
    else
        cmp "$out/$step.json" "$keep/$step.json" && cmp "$out/$step.md" "$keep/$step.md"
        same=$?
        echo "cmp seed 0 vs seed 1, json and md: exit $same" >> "$out/$step.exit"
        cat "$out/$step.exit"
        exit "$same"
    fi
done
