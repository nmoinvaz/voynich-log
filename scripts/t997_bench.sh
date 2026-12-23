#!/bin/bash
# Runs one step of each NAME under CPython and PyPy, times it, and compares every output.
# Usage: t997_bench.sh SCRATCH REPS NAME...
# A NAME ending in p runs that step with the patched copies.
# Appends to SCRATCH/times.csv (name,interpreter,rep,seconds,exit) and SCRATCH/same.csv
# (name,interpreter,rep,file,same as CPython rep 1).
set -u
repo=$(cd "$(dirname "$0")/.." && pwd)
scratch=$(mkdir -p "$1" && cd "$1" && pwd)
reps=$2
shift 2

cpython=${CPYTHON:-$(command -v python3.14)}
pypy=${PYPY:-$(uv python find pypy@3.11)}
timeout=$(command -v gtimeout)
dl=$HOME/Source/voynich-log/dl

for name in "$@"; do
  base=$scratch/$name
  mkdir -p "$base"
  # the old scripts run from a throwaway copy of the repo, so nothing lands in the checkout
  mkdir "$base/repo" || exit 1
  git -C "$repo" archive HEAD | tar -x -C "$base/repo"
  cp "$repo"/scripts/t997_*.py "$base/repo/scripts/"

  for rep in $(seq 1 "$reps"); do
    for interp in cpython pypy; do
      work=$base/work
      mkdir -p "$work/out/results/t924" "$work/home/w527"
      ln -s "$dl" "$work/home/w527/dl"
      ln -s "$work/out/results" "$work/home/w527/results"
      home=$HOME
      case $name in
        t920) cmd=(scripts/t920_recount.py "$dl" "$work/out") ;;
        t924) cmd=(scripts/t924_recount.py mc ZL3b-B V4); home=$work/home ;;
        *p) cmd=(scripts/t997_patched.py "${name%p}" "$work/out") ;;
        *) cmd=(scripts/t997_step.py "$name" "$work/out") ;;
      esac
      python=$cpython
      [ "$interp" = pypy ] && python=$pypy

      start=$(gdate +%s.%N)
      (cd "$base/repo" && env -i HOME="$home" PATH=/usr/bin:/bin PYTHONHASHSEED=0 \
        nice -n 10 "$timeout" 3600 "$python" -s -P -B "${cmd[@]}") \
        > "$work/out/stdout" 2> "$work/stderr"
      status=$?
      seconds=$(echo "$(gdate +%s.%N) - $start" | bc)
      echo "$name,$interp,$rep,$seconds,$status" >> "$scratch/times.csv"

      mkdir -p "$base/$interp"
      mv "$work" "$base/$interp/$rep"
      first=$base/cpython/1/out
      here=$base/$interp/$rep/out
      (cd "$first" && find . -type f; cd "$here" && find . -type f) | sort -u | while read -r f; do
        same=no
        cmp -s "$first/$f" "$here/$f" && same=yes
        echo "$name,$interp,$rep,${f#./},$same" >> "$scratch/same.csv"
      done
    done
  done
done
