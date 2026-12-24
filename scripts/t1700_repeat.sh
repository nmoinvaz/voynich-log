#!/bin/bash
# usage: t1700_repeat.sh DL SCRATCH (empty folder). Run from the repository root.
# Second run of both scripts compared byte for byte, then the counting script under hash seeds 0 to 4.
set -u
dl=$1 new=$2
r=results/t1700
failed=0
step() { echo "$1 exit $2"; [ "$2" -eq 0 ] || failed=1; }
nice -n 10 python3.14 -I -B scripts/t1700.py "$dl" . "$new/again" >/dev/null; step counts $?
nice -n 10 python3.14 -I -B scripts/t1700_blind.py "$new/again" >/dev/null; step blind $?
nice -n 10 python3.14 -I -B scripts/t1700_checks.py "$dl" . "$new/again" >/dev/null; step checks $?
for f in counts.json blind.csv checks.csv; do cmp "$r/$f" "$new/again/$f"; step "cmp $f" $?; done
for seed in 0 1 2 3 4; do
    PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s -P scripts/t1700.py "$dl" . "$new/seed$seed" quick >/dev/null
    step "seed $seed" $?
    cmp "$new/seed0/counts.json" "$new/seed$seed/counts.json"; step "cmp seed $seed" $?
done
exit $failed
