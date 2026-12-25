#!/bin/sh
# t469_solve.sh OUTDIR VARIANT ...: language controls, Voynich and Timm phases for the variants past their positive control.
D=$(dirname "$0"); OUT=$1; shift
TAG=$(echo "$*" | tr ' ' -)
for phase in control voynich timm report; do
  sh "$D/t469_run.sh" "$OUT" $phase "$@" > "$OUT/$phase-$TAG.log" 2>&1; e=$?
  echo "$phase $* exit $e" >> "$OUT/done.txt"; [ $e -eq 0 ] || exit $e
done
