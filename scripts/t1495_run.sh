#!/bin/bash
# usage: t1495_run.sh WORK OUT   (from the repository root; WORK holds the count tables)
set -u
work=$1
out=$2
data=~/Source/voynich-log/dl/ivtff
py() { nice -n 10 python3.14 -I -B "$@"; echo "exit $? ${label}"; }
mkdir -p "$work" "$out"
label=first; py scripts/t1495_count.py "$data" "$work/first"
label=code; py scripts/t1495_count.py "$data" "$work/code" --convention code
for r in readable split drop unknown paragraph gcmap ownlang stream calseed secsd; do
  label=revert_$r; py scripts/t1495_count.py "$data" "$work/revert_$r" --convention code --revert "$r" --reps 0
done
label=check; py scripts/t1495_check.py . "$work" "$out"
