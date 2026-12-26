#!/bin/bash
# T1815: build the binary, then one phase of scripts/t1815_run.py with its log and exit code.
# Usage: t1815_run.sh PHASE [OUTDIR [SCRATCH]]   (SCRATCH defaults to $T1815_SCRATCH)
#        t1815_run.sh repeat SCRATCH             every phase again into SCRATCH/again, then a byte comparison
set -u
cd "$(dirname "$0")/.."
phase=$1
out=${2:-results/t1815}
scratch=${3:-${T1815_SCRATCH:?set T1815_SCRATCH}}
if [ "$phase" = repeat ]; then
    again=$2/again
    for p in control1 control2 control3 gen score hashseeds summary; do
        scripts/t1815_run.sh "$p" "$again/out" "$again/scratch" >/dev/null 2>&1
        echo "t1815_run.sh $p (repeat): exit $?"
    done
    bad=0
    n=0
    for f in $(cd results/t1815 && ls ./*.json ./*.jsonl states/*.txt | grep -v '^./timing.jsonl$'); do
        n=$((n + 1))
        if ! cmp -s "results/t1815/$f" "$again/out/$f"; then
            echo "differs: $f"
            bad=1
        fi
    done
    echo "compared $n files: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"
    exit $bad
fi
(cd gibbs_t1801 && CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release --quiet)
mkdir -p "$out/log" "$scratch"
rc=0
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1815_run.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$scratch" \
    ~/Source/voynich-log/dl "$out" 4 "$phase" >"$scratch/$phase.log" 2>&1 || rc=$?
sed -e "s|$scratch|<scratch>|g" -e "s|$HOME|~|g" "$scratch/$phase.log" >"$out/log/$phase.log"
cat "$out/log/$phase.log"
echo "t1815_run.sh $phase: exit $rc" | tee -a "$out/log/exits.txt"
exit $rc
