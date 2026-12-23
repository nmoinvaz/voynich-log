#!/usr/bin/env bash
# usage: t1662_rerun.sh COPY DL OUT
# Reruns the reviewed code unchanged in COPY, compares its files, then the seed sweep and the recount repeat.
# Run from the repository root, after the blind results are pushed.
copy=$1 dl=$2 out=$3
mkdir -p "$out"
step() {
  "$@"
  echo "exit $? : ${*: -3}"
}
export PYTHONHASHSEED=0
step nice -n 10 python3.14 -B -s "$copy/scripts/t1640.py" check
for s in pairs control score; do
  step nice -n 10 python3.14 -B -s "$copy/scripts/t1640.py" "$s" "$dl" --out "$out"
done
step nice -n 10 python3.14 -B -s "$copy/scripts/t1640_posthoc.py" "$dl" "$out"
for n in pairs control score posthoc; do
  for e in json md; do
    cmp "$copy/results/t1640/$n.$e" "$out/$n.$e"
    echo "cmp $n.$e exit $?"
  done
done
step nice -n 10 python3.14 -B -s scripts/t1662_seeds.py "$copy" "$dl" results/t1662/seeds.json
export PYTHONHASHSEED=4
step nice -n 10 python3.14 -B -s scripts/t1662.py "$dl" "$out/mine.json"
cmp results/t1662/mine.json "$out/mine.json"
echo "cmp mine.json exit $?"
step nice -n 10 python3.14 -B -s scripts/t1662_compare.py "$out/mine.json" "$out/blind.csv"
cmp results/t1662/blind.csv "$out/blind.csv"
echo "cmp blind.csv exit $?"
echo finished
