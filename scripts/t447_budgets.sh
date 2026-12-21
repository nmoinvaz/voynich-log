#!/bin/sh
# t447_budgets.sh W D R WORKERS: T436's nine order-5 cases at each start noise and restart budget of T447, run from voynich-research
W=$1; D=$2; R=$3; N=$4
for z in 0.001 0.1; do
  for b in 4000000:32 2000000:64 1000000:128; do
    m=${b%%:*}; r=${b##*:}; n=noise_${z}_${m}x${r}
    VOYNICH_INIT_NOISE=$z nice -n 10 python3 -I -B "$W/scripts/t436_order5_diag.py" . "$D/bible" "$W/scripts" "$D" "$R/$n.jsonl" "$N" "$m" "$r" > "$R/$n.log" 2>&1
    echo "$n exit $?" >> "$R/done.txt"
  done
done
