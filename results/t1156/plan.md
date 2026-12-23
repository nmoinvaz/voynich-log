# T1156 plan: replay T588

Issue #759. Written before any replay output.

## Scope

Full replay, no subset: the `pages` and `controls` stages of `scripts/t588_section_habits.py`. T588 stopped at its
controls, so the `grid` and `verdict` stages never ran (both assert that the controls passed) and are not run here.
Seeds and settings are those in the script (control text: T581 B seed 910, x .5, p_h .025).

## Expected run time

One small step (the `pages` stage into a scratch folder, output not read) took 1.6 s. `controls` is one generated text
with its reader and six trait measures, so a few minutes with one worker. The Mac is heavily loaded. Cap 60 minutes.

## Commands

From the worktree root. `D=~/Source/voynich-log/dl`, `W` is a new scratch folder. `SLOTDL` is `D`.

```sh
ARGS="~/Source/voynich-research $D/bible $W $D results/t1156/replay $D"   # REPO BIBLES WORK DL OUTDIR SLOTDL
for stage in pages controls; do
  PYTHONHASHSEED=0 gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
    scripts/t1156_one_worker.py scripts/t588_section_habits.py $ARGS $stage > results/t1156/replay/$stage.log 2>&1
done
```

`-P -s -B` replaces `-I`: the script asserts that `PYTHONHASHSEED=0` is read. The old script starts two workers.
`scripts/t1156_one_worker.py` runs it unchanged and holds the pool to one. The old script is not patched.
No solver is used. Solver at `git log -1 --format=%h -- solver`: 73d38a1c.

## Comparison

- Byte compare of `pages.json`, `voynich.json`, `controls.json` and `controls.md` with `results/t588/`. The logs of both
  stages are compared with `results/t588/run.log`.
- Every number in `t588.md` and in findings row F660 is recomputed from the replayed files.
- The model text of the control is compared by the script itself with `results/t581/B_seed910`.

## Decisive numbers

All logged numbers are decisive, including which traits differ between halves and the stop verdict. The script fixes
`PYTHONHASHSEED=0`. Drift rho and p are listed as not decisive on their own; whether drift differs between A's halves
is decisive, since F660 states it.

## Verdict rule (from the issue)

supported if every decisive number in the replayed scope reproduces exactly (or files are byte-identical); refuted if one
differs; undecided if a script cannot run.
