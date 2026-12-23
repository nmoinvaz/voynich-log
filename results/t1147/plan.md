# T1147: replay of T465

Written before any replay run.

## Commands

From the worktree root (origin/main d7c8d698). Research checkout 816e49d8; ZL3b-n.txt
sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc. No solver is used.
No third-party packages are imported. Python 3.14.7. No multiprocessing, so one process.

```sh
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; O=results/t1147/replay
for mode in describe pool run; do
  nice -n 10 uv run -q --no-project python -I -B scripts/t465_bifolio.py $R $D/bible $O/work $D $O $mode
done
```

The script's usage is `REPO BIBLES WORK DL OUT [describe|run]`; `pool` prints the positive-control
pool. Seeds are fixed inside the script (465000+k, 46500+k, 2, 3). No path edits are needed.

## Run time

One load plus one pooled test took 0.15 s (no result printed). The full run is 140 positive draws
and 221 negative or score tests at most, so under 5 minutes even on the loaded machine. The full
replay runs; no subset. Time cap 30 minutes per mode.

## Scope

- results/t465: layout.json, t465.json, run.log, positive_control.svg.
- F562 and the numbers in results/t465/plan.md (layout table, relabelings, pool size).
- results/t465/t465_run1_buggy.json and run1_buggy_control.log come from an earlier script version
  that was never committed. They cannot be replayed and are not decisive.

## Comparison

JSON files are compared byte for byte, then value by value. Set iteration order is randomized per
process, so floats may differ in the last bits; such differences (relative 1e-12 or less) are
listed and count as reproduced only if every count, p-value and verdict is identical.
