#!/bin/sh
# The whole run a second time, compared with results/t1834. Usage: t1834_rerun.sh WORK
here=$(cd "$(dirname "$0")" && pwd)
out=$1/out
for stage in control hashseeds fit heldout; do
  sh "$here/t1834_run.sh" "$1/texts" "$out" $stage || { echo "$stage exit $?"; exit 1; }
  echo "$stage exit 0"
done
status=0
for f in control.json hashseeds.json fit.json heldout.json $(cd "$out" && ls texts/*); do
  if cmp -s "$out/$f" "$here/../results/t1834/$f"; then echo "same $f"; else echo "DIFFERS $f"; status=1; fi
done
exit $status
