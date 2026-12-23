# T1242 plan: replay of T822

Written before any replay output is read.

## Scripts

T822's committed scripts, unchanged: `scripts/t822_wrap.py` and, through it, `t294_catchwords.py`,
`t365_paragraph_formulas.py`, `t679_pairs.py`, `t782_plant.py`, `t789_pairs.py`, `t813_variants.py`.
No file under `scripts/` or the producers' input folders has changed since T822's results commit
(e4091040). `PYTHONHASHSEED=0`, one thread, Python 3.14, numpy, `nice -n 10`, one process.
No solver is used.

Copies:

* `scripts/t1242_t822_run.sh`: `t822_run.sh` with the worktree path changed and the lanes run one after another.
* `scripts/t1242_t822_collect.py` (written after the run): `t822_collect.py` writing to
  `results/t1242/replay` instead of `results/t822`, and skipping companions that were not run.

## Command

    bash scripts/t1242_replay.sh /private/tmp/claude-501/t1242/work

## Run time and subset

Measured on the loaded Mac (load 13 to 15): T294 0.35 s, T679 52 s, T782 gate ZL3b 8 s.
T679's control loop is about 120 null computations in that time, so its 1,000-draw companion is
about 40 minutes per variant. The full replay with all companions is about 3 hours of one process.

Declared subset, about 1 hour:

| Part | V0 | V1 |
|---|---|---|
| T294, T365, T679, T782, T789 at their own 20 draws | run | run |
| T782 gates at 1,000 draws, ZL3b and IT2a | not run | run |
| T789 at 1,000 draws | not run | run |
| T679 at 1,000 draws | not run | not run |

Also not replayed: T822's second V1 run (this replay of V1 against the committed V1 is that
comparison) and its two probes that stopped before any score.

## Decision

Supported if every decisive number in the replayed scope reproduces exactly or the file is
byte-identical; refuted if a decisive number differs; undecided if a script cannot run.
Decisive numbers are those in F913 and the README's finding tables from the 20-draw runs, plus the
replayed 1,000-draw bars. No producer here uses `t156_161.js()` drift.

## Addendum, after the declared subset ran

The subset took 9 minutes, far under the estimate, so the parts marked "not run" for the
1,000-draw companions are run too: T782 gates and T789 on V0, and T679 on V0 and V1. The same
wrapper steps (`f874x-gate`, `f880x`, `f763x`), one process, in `scripts/t1242_companions.sh`.
The declared subset and the decision rule stand; these add compared numbers.

The addendum's steps all ran and exited 0, so nothing is left out of the companions. The collector's
companion skips were then removed: `scripts/t1242_t822_collect.py` differs from T822's only in its output folder.
