#!/bin/bash
# usage: t915_unstated.sh DATA_DIR OUT_CSV ; reruns the recount once per alternative convention
PY=${PY:-python3}
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
echo "switch,checks,fails,first_failing_check,first_failing_detail" > "$2"
for o in base units=nobench units=chars apos=drop first=marked it2a=zl suffix=drop near=eq1 editon=chars ends=any exch=derange epages=all drawing=mid alt=second; do
  args=(); [ "$o" != base ] && args=(--unstated=$o)
  $PY -I -B "$here/t915_recount.py" "$1" "$tmp/$o" "${args[@]}" > "$tmp/log" || exit 1
  n=$(($(wc -l < "$tmp/$o/checks.csv")-1))
  f=$(grep -c ',FAIL,' "$tmp/$o/checks.csv")
  ff=$(grep ',FAIL,' "$tmp/$o/checks.csv" | head -1)
  echo "$o,$n,$f,\"$(echo "$ff" | cut -d, -f1)\",\"$(echo "$ff" | cut -d, -f3-)\"" >> "$2"
done
rm -rf "$tmp"
