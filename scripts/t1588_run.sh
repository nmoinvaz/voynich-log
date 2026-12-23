#!/bin/zsh
# T1588: two full runs of the recount, compared byte for byte. Usage: zsh scripts/t1588_run.sh
set -u
cd "${0:A:h:h}" || exit 1
second=$(mktemp -d) || exit 1
mkdir -p results/t1588/logs
nice -n 10 python3.14 -I -B scripts/t1588_select.py > results/t1588/logs/select.log 2>&1
echo "select exit $?"
for dir in results/t1588 $second; do
  nice -n 10 python3.14 -I -B scripts/t1588_gates.py $dir 2> results/t1588/logs/gates_${dir:t}.err
  echo "gates $([[ $dir = $second ]] && echo second || echo first) exit $?"
done
mv results/t1588/logs/gates_t1588.err results/t1588/logs/gates.log
mv results/t1588/logs/gates_${second:t}.err results/t1588/logs/gates_rerun.log
for f in units power gates gates_null controls; do
  cmp results/t1588/$f.csv $second/$f.csv
  echo "cmp $f exit $?"
done
mv $second ~/.Trash/t1588_second.$$
