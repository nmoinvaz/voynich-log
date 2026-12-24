#!/bin/sh
# Two runs of the blind recount, compared byte for byte. Run from the repository root.
for i in 1 2; do
  nice -n 10 python3.14 -I -B scripts/t1589_recount.py "$HOME/Source/voynich-log/dl" \
    results/t1589/blind$i.json > results/t1589/blind$i.log
  echo "run $i exit $?"
done
cmp results/t1589/blind1.json results/t1589/blind2.json
echo "cmp json exit $?"
cmp results/t1589/blind1.log results/t1589/blind2.log
echo "cmp log exit $?"
