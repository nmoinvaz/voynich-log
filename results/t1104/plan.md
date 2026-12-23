# T1104 plan: replay T765 (#707)

Written and committed before any replay run. The rule is the one in #707.

## Commands

From the worktree root, all through `scripts/t1104_run.sh` (exit codes and times go to
`run.log`):

```sh
scripts/t765_run.sh fixture results/t1104/replay
scripts/t765_run.sh fixture results/t1104/replay --mutate=para    # must fail
scripts/t765_run.sh fixture results/t1104/replay --mutate=class   # must fail
scripts/t765_run.sh fixture results/t1104/replay --mutate=cut     # must fail
scripts/t765_run.sh gate results/t1104/replay
scripts/t765_run.sh score results/t1104/replay
scripts/t765_run.sh report results/t1104/replay
nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1104_graph.py
```

T765's scripts are unchanged. They run `uv ... --with numpy python -I -B` at nice 10,
with at most 2 processes. Seeds are their own (765).

## Copies and helpers

| File | What it is |
|---|---|
| `scripts/t1104_graph.py` | `t765_graph.py` with one line changed by sed: the output folder is `results/t1104/replay` |
| `scripts/t1104_run.sh` | runs the steps above and logs them |
| `scripts/t1104_time.py` | the timing probe |

## Time

`t1104_time.py` took 0.44 s: 500 exchange draws take .08 s (A) and .13 s (B). The
scripts draw 10,000 times in a few tests per section, plus 2,000 bootstrap draws. The
whole replay should take under 5 minutes, so it is run in full, with no subset.

## Inputs

| Input | Value |
|---|---|
| repo | origin/main at 659319cc |
| solver | 73d38a1c, built; no T765 script calls it |
| Python, numpy | 3.14.10, 2.5.5 |
| `ZL3b-n.txt` sha256 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `IT2a-n.txt` sha256 | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

Both transcriptions are read from `~/Source/voynich-research/voynich_20261028/data/`.

## Compare

`gate_*.json`, `score_*.json`, `t765.md` and `t765.svg` are compared byte for byte.
Numbers written by hand in T765's README, plan and F857 are recomputed from the
replayed files.
