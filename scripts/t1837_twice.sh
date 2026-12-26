#!/bin/sh
# Usage: t1837_twice.sh WORK
# Runs the held-out stage at PYTHONHASHSEED 0 and 1 and compares every output.
work=${1:?usage: t1837_twice.sh WORK}
cd "$(dirname "$0")/.." || exit 1
dl="$HOME/Source/voynich-log/dl"

stage() {
    PYTHONHASHSEED=$1 nice -n 10 python3.14 -P -s -B scripts/t1837_scribe.py \
        "$HOME/Source/voynich-research" "$dl/bible" "$work" "$dl" results/t1837 "$dl" run
    code=$?
    echo "run at PYTHONHASHSEED=$1: exit $code"
    [ "$code" -eq 0 ] || exit "$code"
}

mkdir -p "$work" || exit 1
stage 0
first=$(mktemp -d "$work/first.XXXXXX") || exit 1
cp results/t1837/t1837.json results/t1837/t1837.md results/t1837/first_* "$first/" || exit 1
stage 1
same=0 differ=0
for f in "$first"/*; do
    if cmp -s "$f" "results/t1837/${f##*/}"; then same=$((same + 1)); else differ=$((differ + 1)); echo "differs: ${f##*/}"; fi
done
echo "compared: $same identical, $differ differ"
[ "$differ" -eq 0 ]
