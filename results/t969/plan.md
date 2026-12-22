# T969 plan: replay T533

Issue #572. Written before any replay output.

## Scope

Full replay, no subset: T533's two output controls, T518's three controls, the 9 fit runs, the 10 verdict texts and their scores,
then the report and graph scripts. Seeds and settings are those in `scripts/t533_edge_card.py`.

## Expected run time

One small step (setup 2.2 s, one B text with reader 6.4 s, one B score 7.1 s; `scripts/t969_time.py`) gives about 31 jobs of
14 s or less, so under 10 minutes with one worker. The machine is loaded, so the cap is 60 minutes.

## Commands

From the worktree root. `D=~/Source/voynich-log/dl`, `W` is a new scratch folder. `W/res/t533` is the output folder;
`W/res/t530` and `W/res/t525` are links to the committed `results/t530` and `results/t525`, which the script reads.

```sh
ARGS="~/Source/voynich-research $D/bible $W/work $D $W/res/t533 $D"   # REPO BIBLES WORK DL OUTDIR SLOTDL
PYTHONHASHSEED=0 gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
  scripts/t969_run.py scripts/t533_edge_card.py $ARGS > $W/res/t533/t533.log 2>&1
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t533_report.py $ARGS
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t533_graph.py $ARGS
```

The old script starts two workers. `scripts/t969_run.py` runs it unchanged and holds the pool to one worker, to keep to one
working process. Results are keyed by job, so the worker count should not change them. If a number differs, the run is repeated
with the script's own two workers before any verdict. `-P -s -B` replaces `-I` for the main script, which needs `PYTHONHASHSEED=0`.

## Comparison

- Byte compare of `controls.md`, `t533.json`, `t533.md`, `t533.svg`, `t533.log` and the 20 text files with `results/t533/`.
  Log line order depends on the worker count, so the log is compared sorted. The graph footnote names the host.
- Every number in `t533.md` (including its hand-written Reading section) and in findings row F602 is recomputed from the replayed
  JSON files.

## Verdict rule (from the issue)

supported if every decisive number reproduces exactly; refuted if one differs; undecided if a script cannot run.
