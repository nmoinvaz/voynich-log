#!/bin/sh
# Run from the repository root. REPO holds voynich_20261028 and defaults to ~/Source/voynich-research.
REPO=${REPO:-$HOME/Source/voynich-research}
S=$(mktemp -d)
O=results/t1627
log() { echo "$1 exit $2"; }
for s in blind check variants; do
    for k in 0 1; do
        env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1627_$s.py
        log "PYTHONHASHSEED=$k python3.14 -B -s scripts/t1627_$s.py" $?
        f=$O/$s.csv; [ $s = check ] && f=$O/checks.csv; [ $s = variants ] && f=$O/unstated.csv
        cp "$f" "$S/$s.$k"
    done
    cmp "$S/$s.0" "$S/$s.1"; log "cmp of two $s runs" $?
done
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1627_base.py > $O/base.txt; log "scripts/t1627_base.py" $?
for k in 0 1; do
    nice -n 10 python3.14 -I -B scripts/t069_naibbe_sr.py "$REPO" x x "$PWD/dl" > "$S/t069.$k"
    log "python3.14 -I -B scripts/t069_naibbe_sr.py REPO x x dl" $?
done
cmp "$S/t069.0" "$S/t069.1"; log "cmp of two T069 reruns" $?
cp "$S/t069.0" $O/rerun_t069.md
cmp $O/rerun_t069.md results/t069.md; log "cmp of rerun with results/t069.md" $?
