#!/bin/bash
# T821: the five small producers through t821_wrap.py. Usage: t821_small.sh ARM STEP...
# ARM: zl (reproduction, identity map) or it2a (rerun). STEP: t339 t422b t729 t732 t739 t729x t732x
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONHASHSEED=0 PYTHONNOUSERSITE=1
ARM=$1; shift; BASE=${T821_BASE:-results/t821}
R=$HOME/Source/voynich-research; B=$HOME/Source/voynich-log/dl/bible; D=$HOME/Source/voynich-log/dl
PY="uv run --no-project --with numpy python -B -P"
run() { # MAP OUTDIR SCRIPT args...
  local map=$1 out=$2 script=$3; shift 3; mkdir -p "$out"
  local last=${@: -1}; local log=$out/$(basename "$script" .py)_$(basename "$last").log
  local idle=; case $* in *" fixture"*|*" report"*) idle=1;; esac
  T821_IDLE_OK=$idle nice -n 10 $PY scripts/t821_wrap.py "$map" "$D" "$out" "scripts/$script" "$R" "$B" scripts "$D" "$@" > "$log" 2>&1
  echo "$script $map $* exit $?" >> "$out/steps.log"
}
for step in "$@"; do
  case $ARM:$step in
    zl:t339)  run id $BASE/t339/zl t338_339.py $BASE/t339/zl/t338_339.md ;;
    it2a:t339) run it2a $BASE/t339/it2a t338_339.py $BASE/t339/it2a/t338_339.md ;;
    zl:t422b) run id $BASE/t422b/zl t422b_stem_squeeze.py $BASE/t422b/zl/t422b.md ;;
    zl:t729)  run id $BASE/t729/zl t729_marks.py $BASE/t729/zl marks ;;
    it2a:t729) run exchange $BASE/t729/it2a t729_marks.py $BASE/t729/it2a marks ;;
    zl:t732|it2a:t732)
      m=id; [ $ARM = it2a ] && m=exchange; o=$BASE/t732/$ARM
      run $m $o t732_transfer.py $o fixture
      run $m $o t732_transfer.py $o inventory
      for n in ZL3b IT2a GC2a; do run $m $o t732_transfer.py $o gate $n; done
      run $m $o t732_transfer.py $o score
      run $m $o t732_transfer.py $o report ;;
    zl:t739|it2a:t739)
      m=id; [ $ARM = it2a ] && m=it2a; o=$BASE/t739/$ARM
      run $m $o t739_gate.py $o fixture
      for s in 0 1 2 3; do run $m $o t739_gate.py $o sweep $s; done
      run $m $o t739_gate.py $o real
      [ $ARM = zl ] && run $m $o t739_gate.py $o regate
      run $m $o t739_gate.py $o report ;;
    *) echo "unknown $ARM:$step" >&2 ;;
  esac
done
