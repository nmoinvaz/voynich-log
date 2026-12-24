# Usage, from the repository root: sh scripts/t1608_run.sh SCRATCH
set -e
nice -n 10 python3.14 -I -B scripts/t1608_recount.py results/t1608 > results/t1608/recount.txt
for k in 0 1 2 3 4; do
    mkdir -p "$1/seed$k"
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1608_recount.py "$1/seed$k" > "$1/seed$k/recount.txt"
    cmp results/t1608/recount.txt "$1/seed$k/recount.txt"
    cmp results/t1608/checks.csv "$1/seed$k/checks.csv"
    echo "seed $k identical"
done
nice -n 10 python3.14 -I -B scripts/t1608_blind.py | cmp - results/t1608/blind.txt
echo "blind pass identical"
