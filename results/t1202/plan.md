# T1202 plan: replay T571

Issue #805. Written and committed before any replay run.

## Commands

From the worktree root:

    sh scripts/t1202_run.sh results/t1202/replay

It runs, with `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B` (Python 3.14.10, no third-party packages):

    scripts/t571_y_to_q.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl results/t1202/replay ~/Source/voynich-log/dl
    scripts/t571_report.py results/t1202/replay ~/Source/voynich-research ~/Source/voynich-log/dl/bible ~/Source/voynich-log/dl

- The argument order is each script's usage line. Output paths are passed as absolute paths.
- Seeds are the script's own: control B 610, arms A and B 840-844.
- `-I` is not used. The script asserts that the environment is read (`PYTHONHASHSEED=0`).
- No wrapper around the script and no patched copy. Its own pool has two workers.
- `scripts/t1202_run.sh` only records the two commands.

## Revisions

| Repo | Commit |
|---|---|
| voynich-log | 1ac990c1 |
| voynich-research | 816e49d8 |
| solver/ (last change) | 73d38a1c |

No script on T571's import path calls the solver, so none is built. `VOYNICH_APPROX` is unset. The 97 local scripts
on that path and `results/t535` are unchanged since T571's results commit 152131a0.

## Scope and time

One B text (T535 seed 610, through `t550_budget.py ... time`) took 1 s to generate, 1 s to read and 2 s to measure.
T571 has 60 texts, about 5 minutes of one process. This is under 1 hour, so the whole of T571 is replayed.

## Comparisons

- All 60 texts (lines and layout) against `ac2e4f5:results/t571/`, byte for byte, and the six B seed 840 texts
  against `results/t571/`.
- `controls.md`, `t571.json`, `t571.md`, `run.log`, `t571.svg` against `results/t571/`.
- Every number in findings row F645.

Expected differences that do not count:

- `run.log` and the `runs` keys of `t571.json` follow worker completion order. Both are compared by entry.
- The `t571.svg` footer names the host. This run is on an Apple M5 Pro, T571's was on an M5.

## Rule (issue #805)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if a script cannot run.

Drift rho and p are not decisive: they can move with the hash seed, and F645 does not rest on them.
