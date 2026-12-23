#!/bin/bash
# t1523_all.sh OUTDIR: every T1523 output, one process at a time; prints each step's exit code
set -u
out=$(mkdir -p "$1" && cd "$1" && pwd)
cd "$(dirname "$0")/.."
step() {
  local file=$1 code
  shift
  nice -n 10 python3.14 -I -B scripts/t1523_run.py "$@" > "$out/$file"
  code=$?
  [[ $1 == t1523_checks ]] && set -- "$1" "<out>"
  echo "t1523_run.py $* > $file: exit $code"
}
step blind_loader.tsv t1523_counts
step blind_voynich.tsv t1523_recount voynich
step blind_bible.tsv t1523_recount bible
step replay.tsv t1523_replay
step reviewed_voynich.tsv t1523_reviewed voynich
step reviewed_bible.tsv t1523_reviewed bible
step effects.tsv t1523_effects
step checks.log t1523_checks "$out"
