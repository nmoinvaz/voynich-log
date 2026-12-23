#!/bin/sh
# Full recount twice, then byte comparison. Run from the worktree root:
# sh scripts/t1604_run.sh DL RESEARCH SECOND_OUT
dl=$1
research=$2
second=$3
zl=$research/voynich_20261028/data/ZL3b-n.txt
status=0

run() {
    seed=$1
    out=$2
    mkdir -p "$out"
    for step in "recount $dl $out" "judged $dl $zl $out" "cross . $research $dl $out" \
            "compare $dl/ivtff/ZL3b-n.txt $out"; do
        set -- $step
        name=$1
        shift
        PYTHONHASHSEED=$seed python3 -B -s "scripts/t1604_$name.py" "$@" >"$second/$name.seed$seed.log" 2>&1
        code=$?
        echo "t1604_$name.py seed=$seed exit=$code"
        [ "$code" -eq 0 ] || status=1
    done
}

mkdir -p "$second"
run 0 results/t1604
run 4 "$second"
for f in blind.json judged.json cross.json merged_breaks.csv checks.csv unstated.csv summary.json; do
    if cmp -s "results/t1604/$f" "$second/$f"; then echo "same $f"; else echo "DIFFERS $f"; status=1; fi
done
echo "done status=$status"
