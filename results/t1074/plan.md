# T1074 plan: replay T526

Rule: the issue's (#677). Full replay; no subset.

## Commands

From the worktree root, with `R=results/t1074/replay` as an absolute path:

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1074_run.py \
  scripts/t526_fusion_types.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
  /private/tmp/claude-501/t1074_work ~/Source/voynich-log/dl "$R" unused
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1074_run.py \
  scripts/t1074_t526_graph.py
```

The arguments follow the script's usage line (`REPO BIBLES WORK DL OUTDIR UNUSED`). Seeds are fixed in the script (570 to 574; control seeds 480 to 484).

- `scripts/t1074_run.py` runs a script unchanged and holds its pool (2 workers) to 1.
- `scripts/t1074_t526_graph.py` is `t526_graph.py` with its results folder changed to `results/t1074/replay`.

## Run time

One setup took 26 s wall; two cells (A f 0 and B f .06, seed 571) took 4 s and 7 s wall under load above 150. No numbers were printed.
There are 40 cells plus the controls, so the expected time is 5 to 10 minutes. Cap: 1 hour.

## Comparisons

- `t526.md`, `t526.json`, `controls.md` and the four saved texts and layouts: byte comparison, then value by value for the json.
- `t526.svg`: compared apart from the host footnote.
- Every number in F596 against the replayed values.
