#!/bin/bash
# usage: t909_unstated.sh DATA_DIR OUT_CSV ; reruns the recount once per alternative convention
PY=${PY:-python3}
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
echo "switch,checks,fails,parent_keys,first_failing_check" > "$2"
for o in base comma=join drawing=join alt=second bench=no cols=swapped empty=keep types=any; do
  args=(); [ "$o" != base ] && args=(--unstated=$o)
  $PY -I -B "$here/t909_recount.py" "$1" "$tmp/$o" "${args[@]}" > "$tmp/log" || exit 1
  n=$(($(wc -l < "$tmp/$o/checks.csv")-1))
  f=$(grep -c ',FAIL,' "$tmp/$o/checks.csv")
  pk=$(grep '^parent keys,' "$tmp/$o/checks.csv" | cut -d, -f3)
  ff=$(grep ',FAIL,' "$tmp/$o/checks.csv" | head -1 | cut -d, -f1)
  echo "$o,$n,$f,$pk,${ff:-none}" >> "$2"
done
rm -rf "$tmp"
