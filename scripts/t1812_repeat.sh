#!/bin/bash
# T1812: run the scored restarts again into a scratch folder and byte-compare rows and saved states.
set -u
cd "$(dirname "$0")/.."
kept=results/t1812
again=${TMPDIR:-/tmp}/t1812_repeat
mkdir -p "$again"
scripts/t1812_run.sh score "$again" >/dev/null 2>&1 || exit 1
bad=0 n=0
for f in rows.jsonl $(cd $kept && ls states/*.txt) $(cd "$again" && ls states/*.txt); do
    n=$((n + 1))
    cmp -s "$kept/$f" "$again/$f" || { echo "differs: $f"; bad=1; }
done
{ echo "compared $n files: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"; } | tee $kept/repeat.txt
echo "t1812_repeat.sh: exit $bad" >>$kept/log/exits.txt
exit $bad
