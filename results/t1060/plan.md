# T1060 plan: replay of T486

Written before any replay run. The only run so far is `scripts/t1060_time.py`, which prints times only.

## Scope

Full replay, no subset. One run on A took 6.7 s wall (1.5 s CPU) at load about 140. T486 has 192 walk runs
(10 control, 108 scan, 10 chosen, 54 low-j, 10 low-j chosen), so the expected time is about 25 minutes wall.

## Commands

From the worktree root. `S=/private/tmp/claude-501/t1060run`. `S/t467` is a copy of `results/t467`, which the
walk script reads as `OUTDIR/../t467`. `S/t486` is the output folder.

    PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"
    ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible S/work ~/Source/voynich-log/dl S/t486"
    PY scripts/t1060_one_worker.py scripts/t486_walk_unfitted.py ARGS > S/t486/t486.log 2>&1
    PY scripts/t1060_one_worker.py scripts/t486_low_j.py ARGS > S/t486/low_j.log 2>&1
    PY scripts/t486_plot.py S/t486/t486.json S/t467/t467.json S/t486/grid.svg

Seeds are the scripts' own (455-459, charts 4861-4865). `t1060_one_worker.py` cuts each pool from two workers
to one. No old script is changed. Time cap: 2 hours per command.

## Comparison

`cmp` every output against `results/t486/`. `t486.md` there has a hand-written `## Reading` section after the
verdict, so only the part above it is compared byte for byte. Its numbers and those of F564 are checked against
the replayed output. Logs interleave stdout and stderr, so a difference in line order alone is not a mismatch.

Verdict by the issue's rule.
