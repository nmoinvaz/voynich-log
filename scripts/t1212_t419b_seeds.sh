#!/bin/bash
# Rerun t419b under fixed hash seeds and print its two control rows. -I would ignore the seed.
cd "$(dirname "$0")/../results/t1212/tree" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
out=../t419b_seeds
for s in 0 0 1 2 3 4 5 6 7 8 9; do
    PYTHONHASHSEED=$s nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -B \
        ../../../scripts/t1212_t419b_seed.py "$HOME/Source/voynich-research" \
        "$HOME/Source/voynich-log/dl/bible-corpus/bibles" scripts "$HOME/Source/voynich-log/dl" \
        "$out/$s" > /dev/null 2> "$out.err" || { echo "seed $s exit=$?"; exit 1; }
    awk -F'|' -v s="$s" '$2 ~ /^ [AB] $/ { gsub(/ /, ""); print "seed=" s, "layout=" $2, "noclass_q3=" $6, "pass=" $9 }' \
        "$out/$s/t419b.md"
done
