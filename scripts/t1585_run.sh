#!/bin/sh
# T1585: unedited T790 phases on V0, then two independent recounts side by side, then cmp.
# Usage: t1585_run.sh DL_DIR WORK_DIR    (WORK_DIR: a new directory outside the repository)
cd "$(dirname "$0")/.." || exit 1
dl=$1 work=$2 out=results/t1585
mkdir -p "$work/v0" "$work/run1" "$work/run2" || exit 1
cp results/t790/plan.md results/t790/plan.sha256 "$work/v0/" || exit 1
py="nice -n 10 python3.14 -I -B"
status() { echo "$1 exit $2"; [ "$2" -eq 0 ] || exit "$2"; }

for reading in ZL3b IT2a; do
    for phase in gate control; do
        $py scripts/t790_phrase.py "$dl/ivtff" "$dl" "$work/v0" $phase $reading
        status "t790 $phase $reading" $?
    done
done
$py scripts/t790_phrase.py "$dl/ivtff" "$dl" "$work/v0" score
status "t790 score" $?

{
    echo "file,equal_t813_v0,equal_t790"
    for f in "$work"/v0/*.json; do
        name=${f##*/} a=0 b=0
        cmp -s "$f" "results/t813/V0/$name" && a=1
        cmp -s "$f" "results/t790/$name" && b=1
        echo "$name,$a,$b"
    done
} > $out/v0.csv

$py scripts/t1585_recount.py "$dl" "$work/run1" $out &
first=$!
$py scripts/t1585_recount.py "$dl" "$work/run2" "$work/run2/out" &
second=$!
wait $first; a=$?
wait $second; b=$?
status "recount run 1" $a
status "recount run 2" $b

same=0 differ=0
for f in "$work"/run2/out/*.csv "$work"/run2/out/*.json "$work"/run2/out/*.txt "$work"/run2/out/draws/*.json; do
    rel=${f#"$work"/run2/out/}
    if cmp -s "$f" "$out/$rel"; then same=$((same + 1)); else differ=$((differ + 1)); echo "differs $rel"; fi
done
echo "cmp: $same equal, $differ different" | tee $out/cmp.txt
[ "$differ" -eq 0 ]
status "cmp" $?
