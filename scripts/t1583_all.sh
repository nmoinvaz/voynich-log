#!/bin/sh
# Every run of the recount, one process at a time. usage: T1583_SCRATCH=<dir> t1583_all.sh
cd "$(dirname "$0")/.." || exit 1
O=results/t1583/out; X=${T1583_SCRATCH:?}; r=scripts/t1583_run.sh
T386="t386_ab_ends t386_abab t386_copy_runs t386_galen_slot t386_planet_cycle t386_two_keys"
ALL="t086 t127 t156 t201 t294 t363 t365 t373 t123 t413f $T386"
SEEDED="t156 t201 t386_galen_slot t386_planet_cycle t386_abab t386_copy_runs t386_ab_ends"
load() {
    for m in own rare; do
        env PYTHONHASHSEED=0 T1583_CACHE="$X" nice -n 10 python3.14 -B -s scripts/t1583_run.py $m scripts/t1583_loaders.py \
            "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl" "$X/loaders-$m.json"
        echo "$m loaders exit=$?"
    done
    python3.14 -B -s scripts/t1583_loaders_cmp.py "$X/loaders-own.json" "$X/loaders-rare.json" > results/t1583/loaders.md
    echo "loaders compare exit=$?"
}
load
$r own 0 $O/own $ALL
$r era 0 $O/era t127 t123 t201
$r rare 0 $O/rare $ALL
$r era-rare 0 $O/era-rare t127 t123 t201
it=""; for n in $T386; do it="$it $n@it"; done
$r own 0 $O/own $it
$r rare 0 $O/rare $it
for s in 1 2 3 4; do
    $r rare $s $O/seed$s/rare $SEEDED
    $r own $s $O/seed$s/own t201
done
$r rare 0 "$X/again/rare" $ALL
$r era-rare 0 "$X/again/era-rare" t127 t123
for d in rare era-rare; do
    for f in "$X/again/$d"/*.md; do
        cmp -s "$f" "$O/$d/$(basename "$f")"; echo "cmp $d $(basename "$f") exit=$?"
    done
done
echo ALLDONE
