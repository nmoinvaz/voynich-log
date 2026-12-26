#!/bin/sh
# The whole run a second time, compared with results/t1835. Usage: t1835_rerun.sh WORK
here=$(cd "$(dirname "$0")" && pwd)
out=$1/out
for stage in control hashseeds fit heldout; do
  sh "$here/t1835_run.sh" "$1/texts" "$out" $stage || { echo "$stage exit $?"; exit 1; }
  echo "$stage exit 0"
done
status=0
for f in control.json hashseeds.json fit.json heldout.json $(cd "$out" && ls texts/*); do
  if cmp -s "$out/$f" "$here/../results/t1835/$f"; then echo "same $f"; else echo "DIFFERS $f"; status=1; fi
done
exit $status
