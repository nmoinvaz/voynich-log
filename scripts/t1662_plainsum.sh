#!/usr/bin/env bash
# usage: t1662_plainsum.sh COPY DL OUT
# Repeats the reviewed steps under plain float addition and compares every file byte for byte.
copy=$1 dl=$2 out=$3
mkdir -p "$out"
export PYTHONHASHSEED=0
for s in pairs control score posthoc; do
  if [ "$s" = posthoc ]; then
    args=("$copy/scripts/t1640_posthoc.py" "$dl" "$out")
  else
    args=("$copy/scripts/t1640.py" "$s" "$dl" --out "$out")
  fi
  nice -n 10 python3.14 -B -s scripts/t1662_plainsum.py "${args[@]}"
  echo "exit $? : $s"
done
for n in pairs control score posthoc; do
  for e in json md; do
    cmp "$copy/results/t1640/$n.$e" "$out/$n.$e"
    echo "cmp $n.$e exit $?"
  done
done
