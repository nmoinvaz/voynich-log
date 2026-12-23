# T1091 · replay of T637

Written before the replay run. Scripts run unchanged from origin/main at dcc0334b.
Research data from voynich-research at 816e49d8. No subset: the whole of T637 is replayed.

One process, nice -n 10, OMP_NUM_THREADS=1. No pool, seeds or arguments to override.

Measured before this plan: the `--mutate=opening` and `--mutate=self` control runs each
took about 1 s and stopped at their checks. Expected full run: under 5 minutes. Cap: 1 hour.

## Commands

From the worktree:

    PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"
    ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl"
    $PY scripts/t637_openings.py $ARGS > results/t1091/replay/t637.md
    $PY scripts/t637_openings.py $ARGS --mutate=opening|identity|self

The script makes a temporary directory under results/t637/ for the rendered GC text and
removes it. It writes no file that stays there.

## Comparison

- `results/t1091/replay/t637.md` against `results/t637/t637.md`, byte for byte.
- Every number in `results/t637/README.md` and `plan.md` and in findings row F715 against the
  replayed report.
- Each of the three mutations must exit nonzero before any GC measurement.

Supported if every decisive number reproduces exactly; refuted if one differs; undecided if
the script cannot run.
