#!/bin/bash
# usage: t1209_run.sh OUTDIR
set -u
cd "$(dirname "$0")/.." || exit 1
out=$1
mkdir -p "$out" || exit 1
dl=$HOME/Source/voynich-log/dl
run() {
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B \
        scripts/t659_final.py "$HOME/Source/voynich-research" "$dl/bible" scripts "$dl" "$@"
}
: > "$out/exits.txt"
run > "$out/tables.md"
echo "main $?" >> "$out/exits.txt"
for m in left join self plant center; do
    run "--mutate=$m" > "$out/mutate_$m.txt" 2> "$out/err"
    echo "$m $?" >> "$out/exits.txt"
    tail -1 "$out/err" >> "$out/mutate_$m.txt"
done
mv "$out/err" "$HOME/.Trash/t1209_err_$$"
cmp results/t659/tables.md "$out/tables.md"
echo "cmp tables.md $?" >> "$out/exits.txt"
cat "$out/exits.txt"
