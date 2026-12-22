# T987 plan: replay T348

Fixed before any replay run.

Scripts run unchanged: `scripts/t348_vertical_avoid.py` (seed 348, 1000 permutations).
Scope is the full T348 replay, both transcriptions. No subset.

Extra, declared: F350's correction column quotes F353's clean post-gap figure (.88, z -1.6).
`scripts/t357_null_audit.py` (seeds as in the script) is rerun on ZL3b-n to check those two numbers only.

Commands, from the worktree root, one process each, `timeout` cap 1800 s:

```sh
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; W=<scratch>
for T in ZL3b IT2a; do
  nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t348_vertical_avoid.py \
    $R $D/bible $W $D voynich_20261028/data/$T-n.txt results/t987/t348_$T-n.md
done
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t357_null_audit.py \
  $R $D/bible $W $D voynich_20261028/data/ZL3b-n.txt results/t987/t357_ZL3b-n.md
```

Timing: loading plus one post-gap permutation test (1000 permutations) took 0.33 s.
Expected: under 3 minutes per T348 run, under 10 minutes for T357.

Check: `cmp` against the committed result files, then each number in results/t348_*-n.md and F350.
Verdict by the issue's rule.
