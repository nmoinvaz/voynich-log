# T1002 plan: replay T619

Fixed before any replay run.

## Scope

Full replay, no subset. `scripts/t619_plume.py` runs unchanged with the seed in the script
(Random(619)). One small step (imports and loading ZL3b) took 7.6 s wall, mostly environment
start. The full run is expected to take under 2 minutes. Cap: 30 minutes per command.

## Commands

From the worktree root, one process at a time, stdout into results/t1002/replay/.

```sh
export PYTHONDONTWRITEBYTECODE=1
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
A=(~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl)
py scripts/t619_plume.py $A > results/t1002/replay/t619.md
py scripts/t619_plume.py $A --mutate=drop-pair > results/t1002/replay/mutate.md
```

The second command is the check in results/t619/README.md: it should give zero pair detections
in both transcriptions and exit nonzero before scoring.

## Comparison

- `cmp` of replay/t619.md with results/t619/t619.md.
- Every number in results/t619/README.md and findings row F689.
- Verdict by issue #605: supported if every decisive number reproduces exactly, refuted if one
  differs, undecided if a script cannot run.
