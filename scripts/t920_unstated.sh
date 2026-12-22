#!/bin/bash
# usage: t920_unstated.sh DATA_DIR OUT_CSV [DRAWS] ; reruns the recount once per alternative convention
PY=${PY:-python3}
here=$(cd "$(dirname "$0")" && pwd)
draws=${3:-2000}
tmp=$(mktemp -d)
echo "switch,draws,checks,fails,first_failing_check,first_failing_detail" > "$2"
for o in base near=slots drop=cut single=last strata=multi corr=pairend corr=token gallows=first band=multi p=plain edit=letters suffix=drop; do
  args=(); [ "$o" != base ] && args=(--unstated=$o)
  $PY -I -B "$here/t920_recount.py" "$1" "$tmp/$o" --draws=$draws "${args[@]}" > "$tmp/log" || exit 1
  n=$(($(wc -l < "$tmp/$o/checks.csv")-1))
  f=$(grep -c ',FAIL,' "$tmp/$o/checks.csv")
  ff=$(grep ',FAIL,' "$tmp/$o/checks.csv" | head -1)
  echo "$o,$draws,$n,$f,\"$(echo "$ff" | cut -d, -f1)\",\"$(echo "$ff" | cut -d, -f3-)\"" >> "$2"
done
rm -rf "$tmp"
