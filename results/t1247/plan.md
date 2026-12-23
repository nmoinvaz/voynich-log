# T1247: replay of T872

Written before any replay run. Rule: issue #850.

## Commands

From the worktree root, one process at `nice -n 10`, each under a 600 s cap.
`py` = `uv run -q --no-project --with numpy python -I -B`.
`A` = `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`
(the README's four arguments; `$REPO`, `$DATA/bible`, `scripts`, `$DATA`).

| # | Command | Writes | Expected exit |
|---|---|---|---|
| 1 | `py scripts/t872_gate.py A --verify` | nothing | 2 (power gate) |
| 2 | `py scripts/t1247_t872_gate.py A` | results/t1247/replay/*.csv | 2 |
| 3 | `py scripts/t872_gate.py A --verify --mutate=gap` | nothing | 1 (fixture fails) |
| 4 | `py scripts/t872_gate.py ~/Source/voynich-research --verify` | nothing | beside only |

`scripts/t1247_t872_gate.py` is `t872_gate.py` with only the `OUT` line changed.
Command 4 tests the F956 note about the shorter replay line. It does not enter the verdict.

Seed: Random(872), fixed in the script. No subset: the full replay runs.

## Run time

Importing the script and its modules, without running the gate, took 0.4 s (load average about 11).
The gate is 800 draws over small convolutions plus the T863 reproduction. Expected: under 1 minute.

## Decisive

- coverage.csv, margins.csv, gate.csv and trials.csv byte-identical to results/t872.
- F956 and results/t872/README.md numbers follow from those files.
- The T863 reproduction and fixtures pass; the gap mutation fails.

No solver, worker pool or drift statistic is involved.
