# T1173 · Replay plan for T728

Written before any replayed value. Full replay, no subset.

## Code and inputs

- Worktree of origin/main at 08e52c63, T728's scripts unchanged.
- Research checkout `~/Source/voynich-research` at 816e49d.
- Data `~/Source/voynich-log/dl` and `dl/bible`.
- Python 3.14.10, NumPy 2.5.5 from `uv run --no-project --with numpy`.
- The probe saw no subprocess, so no solver is built or called. Last solver
  commit on origin/main: 73d38a1c. `VOYNICH_APPROX` is unset.
- [inputs.sha256](inputs.sha256) lists every script and data file the probe read.

## Commands

`scripts/t1173_run.sh`, from the worktree root. One process at a time,
`nice -n 10`, BLAS threads 1. It runs:

```sh
P="nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B"
A="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
$P scripts/t728_thirds.py $A --control > results/t1173/replay/control.md
$P scripts/t728_thirds.py $A           > results/t1173/replay/tables.md
# both again into control-again.md and tables-again.md
$P scripts/t728_thirds.py $A --mutate={edit,comma,it,page,edge}   # each must exit nonzero
$P scripts/t1173_graph.py > results/t1173/replay/graph.out
```

`scripts/t1173_graph.py` is a sed-patched copy of `t728_graph.py`. The only
change is its folder, `results/t728` to `results/t1173/replay`.

`t728_thirds.py` makes and removes its own temporary folder under
`results/t728/`. It writes no file there that stays.

Seeds and draws are fixed in the old code (Random(728), ten seeds, 2,000 draws).

## Run time

`scripts/t1173_probe.py`, printing times only: load 1.6 s, one ten-seed sample
of B 2.6 s, 4.3 s in all. The four report runs need under 50 samples together,
so the whole replay should take under 5 minutes.

## Comparison and rule

Byte comparison of `control.md`, `tables.md` and `t728.svg` with
`results/t728/`. Then every number in T728's README, plan, control and tables,
in F819 and in the T728 task row. The verdict rule is the one in issue #776:
supported if every decisive number reproduces exactly, refuted if one differs,
undecided if a script cannot run. The graph's footnote records the host, so a
difference confined to it does not count.

The import chain loads `t156_161.py`. T728 reports no drift rho or p, so
neither is compared or decisive.
