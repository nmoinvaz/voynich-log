#!/bin/zsh
# T1588: two full runs of the recount, compared byte for byte. Usage: zsh scripts/t1588_run.sh
set -u
cd "${0:A:h:h}" || exit 1
second=$(mktemp -d) || exit 1
mkdir -p results/t1588/logs
nice -n 10 python3.14 -I -B scripts/t1588_select.py > results/t1588/logs/select.log 2>&1
echo "select exit $?"
for dir in results/t1588 $second; do
  name=$([[ $dir = $second ]] && echo second || echo first)
  nice -n 10 python3.14 -I -B scripts/t1588_gates.py $dir 2> results/t1588/logs/gates_${dir:t}.err
  echo "gates $name exit $?"
  nice -n 10 python3.14 -I -B scripts/t1588_check.py $dir > results/t1588/logs/check_${dir:t}.out
  echo "check $name exit $?"
done
mv results/t1588/logs/gates_t1588.err results/t1588/logs/gates.log
mv results/t1588/logs/gates_${second:t}.err results/t1588/logs/gates_rerun.log
mv results/t1588/logs/check_t1588.out results/t1588/logs/check.log
mv results/t1588/logs/check_${second:t}.out results/t1588/logs/check_rerun.log
for f in units power gates gates_null controls equal controls_code checks power20; do
  cmp results/t1588/$f.csv $second/$f.csv
  echo "cmp $f exit $?"
done
cmp results/t1588/logs/check.log results/t1588/logs/check_rerun.log
echo "cmp check.log exit $?"
mv $second ~/.Trash/t1588_second.$$
