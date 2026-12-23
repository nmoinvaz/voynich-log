#!/bin/sh
# Usage: t1500_run.sh OUTDIR   (run from the repository root)
set -e
out=$1
zl=$HOME/Source/voynich-log/dl/ivtff/ZL3b-n.txt
lat=$HOME/Source/voynich-log/dl/bible/Latin.xml
timm=$HOME/Source/voynich-research/voynich_phase6/data/timm_generated_text.txt
py="nice -n 10 python3.14 -I -B"
$py scripts/t1500_recount.py $zl $lat $timm $out/blind.json >/dev/null
for seed in 1500 207; do
  for braces in keep drop; do
    $py scripts/t1500_conv.py $zl $lat $timm $seed $braces $out/conv_${braces}_$seed.json
  done
done
$py scripts/t1500_checks.py results/t207_208.md findings.csv $out/conv_keep_1500.json $out/conv_drop_1500.json $out/checks.csv
$py -c 'import runpy, sys; sys.path.insert(0, "scripts"); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' \
  scripts/t1500_explore.py $zl 1500 $out/explore_stated_rule.json
