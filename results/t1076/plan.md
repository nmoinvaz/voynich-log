# T1076 plan: replay T558

Issue #679. Written before any replay output.

## Scope

Full replay, no subset: the one run of `scripts/t558_it2a_split.py`, which covers T540's `main()` on ZL3b (the reproduction
control), the IT2a premise and controls, the IT2a scoring and the exploratory tables. Seeds and draws are those in the
scripts.

## Expected run time

One small step (`scripts/t1076_time.py`): setup 0.5 s, parsing and analyzing IT2a under 0.1 s each, 500 null draws under
0.1 s. The full run has a few 10,000-draw nulls and the random-join enumeration, so under 5 minutes with one process.

## Commands

From the worktree root. `D=~/Source/voynich-log/dl`, `S` is the session scratch folder.

```sh
ARGS="$HOME/Source/voynich-research $D/bible $S/work $D results/t1076/replay $D"   # REPO BIBLES WORK DL OUTDIR SLOTDL
TMPDIR=$S/tmp nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B \
  scripts/t558_it2a_split.py $ARGS > results/t1076/replay/run.log 2>&1
```

No old script is patched. `TMPDIR` keeps the script's temporary comma-joined ZL file out of the shared temp folder.

## Comparison

- Byte compare of `controls.md`, `t558.json`, `t558.md`, `run.log`, `zl_t540/controls.md`, `zl_t540/t540.json` and
  `zl_t540/t540.md` with `results/t558/`. `plan.md` is a hand-written input and is not regenerated.
- The three `zl_t540` files are also compared with `results/t540/`.
- Every number in findings row F631 is checked against the replayed files.

## Verdict rule (from the issue)

supported if every decisive number reproduces exactly or files are byte-identical; refuted if a decisive number differs;
undecided if a script cannot run.
