#!/bin/sh
# Second pass twice at hash seed 0, then at seeds 1 to 4. Usage: sh scripts/t1565_run.sh SCRATCHDIR
set -e
scratch=$1
run() { env PYTHONHASHSEED="$1" nice -n 10 python3.14 -B -s scripts/t1565_recount.py "$2"; echo "seed $1 exit $?"; }
run 0 results/t1565/recount.json
run 0 "$scratch/again.json"
cmp results/t1565/recount.json "$scratch/again.json" && echo "two runs identical"
for k in 1 2 3 4; do
    run $k "$scratch/seed$k.json"
    cmp results/t1565/recount.json "$scratch/seed$k.json" && echo "seed $k identical to seed 0"
done
