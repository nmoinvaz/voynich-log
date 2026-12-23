# T1230 plan: replay of T783

[Issue 833](https://github.com/nmoinvaz/voynich-log/issues/833). Written before any full run.

## Scope

The full replay, with no subset. T783 has one script, `scripts/t783_comments.py`,
no seeds and no nulls. Its one argument is the ignored `dl` folder, plus an
optional deliberate fault.

## Commands

From the worktree root:

```sh
RUN="nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B"
$RUN scripts/t1230_run.py "$PWD/dl" > results/t1230/replay/stdout.txt
for f in ambiguous literal threshold alignment; do
  $RUN scripts/t1230_run.py "$PWD/dl" $f
done
python3.14 -I -B scripts/t1230_compare.py
```

The four fault runs are T783's README checks. Each must stop with an error
and write nothing. The compare script only reads; it is written after this
plan and before reading the replay's numbers.

## Wrappers and data

- `scripts/t1230_run.py` imports T783's script and sets its `OUT` to
  `results/t1230/replay`. Without it the run would overwrite `results/t783`.
  Nothing else changes.
- `dl/ivtff` is a link to `~/Source/voynich-log/dl/ivtff`.
- `dl/t748_zl` is a link to `~/Source/voynich-log/dl/t1047_zl`. The original
  `dl/t748_zl` cache is gone from this machine. The script checks each of the
  13 files against the recorded SHA-256, and all 13 matched before this plan.
- Inputs from the worktree at origin/main `a178a038`: `results/t748/sources.md`,
  `results/t442/sources.md` and `results/t782/tables.md`, none changed since
  T783's commit `53ee66f2` by git log, and `scripts/t781_stars.py`, the same.
- No solver is called. No script here imports `t156_161.py`, and there is no
  drift value.
- Python 3.14.10, numpy 2.5.5.

## Run time

One small step (import, the fixture and one parse of ZL3b) took 0.08 s,
0.14 s wall with `uv`. The full run reads 13 files and should take under a
minute in one process.

## Comparisons

- `cmp` for each of `sources.csv`, `alignment.csv`, `gate.csv`, `stars.csv`,
  `star_notes.csv`, `pairs.csv`, `plant_notes.csv`, `flags.csv`,
  `coverage.csv` and `tables.md` against `results/t783/`.
- Every number stated in `results/t783/README.md`, `results/t783/plan.md` and
  findings row F878, rederived from the replayed files.

All are decisive except numbers T783 quotes from another task, which its
script does not compute. `star_notes.csv` is over 100 kB, so it is kept out of
git and listed in `replay/texts.sha256`.
