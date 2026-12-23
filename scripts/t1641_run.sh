#!/bin/bash
# usage: t1641_run.sh <dl> <scratch>
# Recount under the code's convention twice (hash seeds 0 and 1), then T1624's committed script on a copy.
cd "$(dirname "$0")/.." || exit 1
dl=$(cd "$1" && pwd -P)
work=$2
mkdir -p "$work/final0" "$work/final1" results/t1641/final
for k in 0 1; do
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1641_final.py run "$dl" "$work/final$k"
    echo "final$k exit $?"
done
cmp "$work/final0/values.json" "$work/final1/values.json"
echo "final cmp exit $?"
cp "$work/final0/values.json" results/t1641/final/values.json

copy="$work/copy"
git clone -q --shared --no-checkout . "$copy"
git -C "$copy" checkout -q ea7f9495 -- scripts/t1624.py scripts/t1624_run.sh \
    scripts/t1624_repeat.sh scripts/t442_ivtff.py scripts/t442_load.py results/t442/t442b_tables.json results/t1624
echo "copy exit $?"
(cd "$copy" && python3.14 -I -B scripts/t1624.py check)
echo "their check exit $?"
(cd "$copy" && bash scripts/t1624_repeat.sh "$dl" "$work/theirs")
echo "their repeat exit $?"
