#!/bin/bash
# Run one rerun and keep its output under results/t1598/.
# Usage: t1598_one.sh WORKDIR LOADER RANKS NAME SEED [PASS]
set -u
work=$1 loader=$2 ranks=$3 name=$4 seed=$5 pass=${6:-1}
root=$(cd "$(dirname "$0")/.." && pwd)
tag=$name.$loader.$ranks.s$seed
dir=$work/pass$pass/$tag
logs=$root/results/t1598/logs out=$root/results/t1598/out
[ "$pass" = 1 ] || { logs=$dir/logs; out=$dir/kept; }
[ ! -e "$dir" ] || { echo "work directory already used: $tag" >&2; exit 2; }
mkdir -p "$dir/out" "$logs" "$out"
args=()
case $name in
  t487_sweep) args=("$dir/out") ;;
  t498_sheet_mutate) args=("$dir/out"); mkdir -p "$dir/t467"; cp "$root"/results/t467/t467.json "$root"/results/t467/*.lines.jsonl "$dir/t467/" ;;
esac
cd "$root" || exit 1
start=$(date +%s)
env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -P -s -B scripts/t1598_run.py "$loader" "$ranks" "$name" ${args[@]+"${args[@]}"} \
  >"$dir/stdout" 2>"$dir/stderr"
code=$?
seconds=$(($(date +%s) - start))
clean() { sed -e "s|$dir|<scratch>|g" -e "s|$HOME/|~/|g" "$1"; }
clean "$dir/stdout" >"$logs/$tag.out"
clean "$dir/stderr" >"$logs/$tag.err"
case $name in
  t487_sweep) cp "$dir/out/sweep.json" "$out/$tag.sweep.json"; cp "$dir/out/t487.md" "$out/$tag.md" ;;
  t498_sheet_mutate) cp "$dir/out/t498.json" "$out/$tag.json"; cp "$dir/out/t498.md" "$out/$tag.md" ;;
esac
printf '%s\texit=%s\tseconds=%s\n' "$tag" "$code" "$seconds"
exit $code
