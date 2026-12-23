# T1241 · Replay of T816

[Issue 844](https://github.com/nmoinvaz/voynich-log/issues/844). Rule fixed in the issue before
running. Written before any T816 step other than its timing pilot, which computes no observed
statistic.

## Scope

Full replay, no subset. T816 covers F909.

## Step time

`scripts/t816_pilot.py`, unchanged, on this Mac mini (M5 Pro, load about 9): 0.526 s per pooled
batch of 20, 0.0263 s per shuffle (recorded on the original M5: 0.746 s and 0.0373 s). Expected
one-process time is about 20 minutes: 21 distinct inputs, 1,500 shuffles each, sampled once and
verified once. The limit is 1 hour, so nothing is cut.

## Path changes

Each patched copy differs from the original in one line:

| Copy | Original | Change |
|---|---|---|
| `scripts/t1241_bar.py` | `scripts/t816_bar.py` | `OUT` is `results/t1241/replay` |
| `scripts/t1241_summary.py` | `scripts/t816_summary.py` | imports `t1241_bar` |
| `scripts/t1241_graph.py` | `scripts/t816_graph.py` | `OUT` is `results/t1241/replay` |

`pilot.txt` and `machine.txt` are copied from `results/t816` into the replay folder before the
run. They are inputs: the sampler reads K from the first and the graph prints the second. Neither
counts as a reproduced file. K stays 25, which is also what this pilot gives.

## Commands

From the worktree root, with `DL=~/Source/voynich-log/dl`, python3.14 and at most two processes:

```sh
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" check
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" sample pooled   # with split, side by side
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" sample split
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" verify pooled   # with split, side by side
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" verify split
nice -n 10 python3.14 -I -B scripts/t1241_summary.py
nice -n 10 python3.14 -I -B scripts/t1241_graph.py
nice -n 10 python3.14 -I -B scripts/t1241_bar.py "$DL" --mutate=rng    # must exit nonzero
nice -n 10 python3.14 -I -B scripts/t1241_summary.py --mutate=tie      # must exit nonzero
```

`sample pooled` and `sample split` together are T816's documented two-worker form of `sample all`.

## Comparison

Byte compare `frozen.json`, the 21 draw files, `batches.csv`, `cells.csv`, `decision.txt`,
`tables.md` and `spread.svg`. Compare every number in `results/t816/README.md` and in F909 with
the replayed outputs. Timing values in `pilot.txt` depend on the machine and are not decisive.
No script computes drift.

## Versions

The solver is not called. It was built anyway at solver commit 73d38a1c.
