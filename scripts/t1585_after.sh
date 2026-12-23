#!/bin/sh
# T1585: builder checks, comparison with T816 and graph, each run twice and compared.
# Usage: t1585_after.sh DL_DIR WORK_DIR    (WORK_DIR: a new directory outside the repository)
cd "$(dirname "$0")/.." || exit 1
dl=$1 work=$2 out=results/t1585
mkdir -p "$work/first" || exit 1
py="nice -n 10 python3.14 -I -B"
status() { echo "$1 exit $2"; [ "$2" -eq 0 ] || exit "$2"; }

for pass in 1 2; do
    $py scripts/t1585_builders.py "$dl" "$work/build$pass" $out
    status "builders pass $pass" $?
    $py scripts/t1585_checks.py $out
    status "checks pass $pass" $?
    $py scripts/t1585_graph.py $out > "$work/graph$pass.txt"
    status "graph pass $pass" $?
    for f in builders.csv checks.csv spread.svg; do
        if [ $pass -eq 1 ]; then
            cp $out/$f "$work/first/$f" || exit 1
        else
            cmp $out/$f "$work/first/$f"
            status "cmp $f" $?
        fi
    done
done
