# T1164 · Replay of T638

Replay T638's committed scripts, unchanged, with its own seeds (Random(638), editor seeds
63800 + 100e + s) and arguments, as the commands block of results/t638/README.md states.

```sh
timeout 3600 sh scripts/t1164_run.sh /private/tmp/claude-501/t1164_tree
```

Stages: t638_marks.py facts, controls, score, posthoc, then t638_recompute.py.

- The scripts write controls.json next to their own tree, so they run from a scratch copy of
  scripts/ plus results/t583, t586, t611 and t635. results/t638 is not copied and not touched.
- scripts/t1164_serial.py replaces the script's two-worker pool with a serial one. One process.
- Inputs: ~/Source/voynich-research at 816e49d8 (ZL3b-n, IT2a-n), ~/Source/voynich-log/dl
  (ivtff GC2a, FG2a, IT2a). Packages: numpy. No solver.
- Expected run time: under 10 minutes on a loaded machine. Timed step: one simulated editor
  run 0.29 s, one parse 0.22 s; 140 editor runs in the controls. Full replay, no subset.

## Comparison

Each output is diffed against the file of the same name in results/t638. Then every number in
its README.md and in F717 is compared. Decisive: the two readings' counts, D, interval, p and
call; the controls' call counts and gate; the paragraph-split moves and y-shares. The scripts
do not use t156_161, so no drift values are involved.
