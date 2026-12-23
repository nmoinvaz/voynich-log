# T1183 plan (issue #786): replay T778

Written before any phase that reads an observed D. The rule is the issue's.

## Commands

`scripts/t1183_run.sh`, which calls in this order:

| Step | Command | Expected exit |
|---|---|---|
| fixture | `t1183_t778_run.sh fixture` | 0 |
| 8 mutations | `t1183_t778_run.sh fixture --mutate={lowgate,nostrat,nolen,noleave,dflip,gateb,swapplant,adjacent}` | 1 |
| count | `t1183_t778_run.sh count` | 0 |
| gate | `t1183_t778_run.sh gate ZL3b` and `gate IT2a`, side by side | 0 |
| score | `t1183_t778_run.sh score ZL3b` and `score IT2a`, side by side | 0 |
| beside | `t1183_t778_run.sh beside ZL3b` and `beside IT2a`, side by side | 0 |
| report | `t1183_t778_run.sh report` | 0 |
| graph | `python3.14 -I -B scripts/t1183_graph.py` | 0 |

The command inside is T778's, run from `~/Source/voynich-research`:

    PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy \
      python -P -s -B <worktree>/scripts/t778_restart.py . ~/Source/voynich-log/dl/bible <worktree>/scripts \
      ~/Source/voynich-log/dl <worktree>/results/t1183/replay <phase> [reading]

`-P -s -B` with `PYTHONHASHSEED=0` is what T778 ran. It is kept in place of `-I`, which would ignore the hash seed.
Seeds are the script's own (778, 788, 778000 + i). No solver is called.

## Patched copies

| Copy | Change |
|---|---|
| `scripts/t1183_t778_run.sh` | `S` points at this worktree's `scripts`, `OUT` at `results/t1183/replay` |
| `scripts/t1183_graph.py` | output folder is `results/t1183/replay` |

## Setup

* Scripts, their imports and `results/t778` are unchanged from 67ed16ac (T778's results commit) to origin/main.
* Python 3.14.10, numpy 2.5.5 (T778 did not record either).
* `~/Source/voynich-research` at 816e49d. Inputs in `~/Source/voynich-log/dl/ivtff`, dated 2026-12-21, before T778 ran:
  * ZL3b-n.txt `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
  * IT2a-n.txt `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`

## Run time

Full replay, no subset. The fixture took 0.26 s. T778's done files put the gates and both later phases within about 66 s
of each other, so the whole run is a few minutes of one process.

## What is compared

* Decisive: every value in `count.json`, `gate_*.json`, `score_*.json`, `beside_*.json`; `tables.md`; the logs; the numbers
  in T778's README and plan and in F870.
* Not decisive: clock times in `done.*.txt`; file paths in mutation tracebacks; the host line in `t778.svg`.
* T778 imports nothing from `scripts/t156_161.py`, so it computes no drift value.
