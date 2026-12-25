#!/bin/bash
# T1808 runs. Usage: t1808_run.sh control|check|corpus|build|solve DL BIBLES OUT
set -u
here=$(cd "$(dirname "$0")" && pwd)
phase=$1 dl=$2 bib=$3 out=$4
py() { nice -n 10 python3.14 -B -s "$@"; }
mkdir -p "$out"
case $phase in
  control|check|corpus)
    py "$here/t1808_eval.py" "$dl" "$bib" "$phase" > "$out/$phase.jsonl"
    echo "$phase exit $?" ;;
  build)  # two builds side by side, then builds under five hash seeds
    PYTHONHASHSEED=0 py "$here/t1808_lm.py" "$dl" "$bib" "$out/a" > "$out/build_a.sha256" & a=$!
    PYTHONHASHSEED=0 py "$here/t1808_lm.py" "$dl" "$bib" "$out/b" > "$out/build_b.sha256" & b=$!
    wait $a; x=$?; wait $b; echo "build a exit $x, b exit $?"
    diff -r "$out/a" "$out/b"; echo "diff of the two builds exit $?"
    for k in 1 2 3 4; do
      PYTHONHASHSEED=$k py "$here/t1808_lm.py" "$dl" "$bib" "$out/seed" > "$out/build_seed$k.sha256"
      echo "build seed $k exit $?"
      cmp "$out/build_a.sha256" "$out/build_seed$k.sha256"; echo "compare seed $k exit $?"
    done ;;
esac
