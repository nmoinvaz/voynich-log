# T1237 · Does T804 reproduce on a replay of its own scripts?

Plan, written before any run of `scripts/t804_audit.py`. Rule: issue #840 and the T1237 row of `tasks.csv`.

## What is replayed

`scripts/t804_audit.py`, the only script of T804 (commit 283a1136), unchanged. It reads `findings.csv`,
`tasks.csv` and 43 T-task result files. It has no seeds, runs no solver and reads nothing under `dl/`.
It writes `items.csv` and `README.md`. `results/t804/plan.md` is hand-written and is not an output.

## Scope, fixed now

The ledger has grown since T804. A parse of the current `findings.csv` (`scripts/t1237_time.py`) gives 74
undecided findings from F705 on: 53 in F705-F894 and 21 above F894. The script asserts that its 53
hard-coded items equal the whole set, so it is expected to stop on the current file.

T804's claim (F906) is bounded: "of 53 undecided findings from F705 to F894". Three arms:

| Arm | Data given to the unchanged script | Role |
|---|---|---|
| current | the worktree as it is | recorded; expected to fail the assert |
| scope | current `findings.csv` cut after F894 (first 895 lines), current `tasks.csv` and `results/` | **decisive** |
| commit | `findings.csv`, `tasks.csv`, `results/` from T804's commit 283a1136 | check, not decisive |

The cut is made by the wrapper `scripts/t1237_run.sh` in a scratch folder. It is not a change to the
script. If the scope arm cannot run, the verdict is undecided.

## Decision rule

- supported: in the scope arm, `items.csv` and `README.md` are byte-identical to `results/t804/`, or every
  number in them is equal; and every number in the F906 row follows from the replayed files.
- refuted: a decisive number differs (report file:line of both values and the cause).
- undecided: the script cannot run in the scope arm.

The `refs` column holds line numbers. A moved line number with an equal value is reported, not decisive.
Drift, seeds and hash order do not apply (standard library only, no sampling).

## Commands

From the worktree root. No solver is called, so none is built (`git log -1 -- solver`: 73d38a1c).

```
nice -n 10 python3.14 -I -B scripts/t1237_time.py .
nice -n 10 bash scripts/t1237_run.sh SCRATCH
python3.14 -I -B scripts/t1237_compare.py . > results/t1237/compare.md
```

The wrapper runs, in each arm, `python3.14 -I -B scripts/t804_audit.py ROOT results/t1237/replay/ARM`.
Python 3.14.10. One process.

## Run time

The ledger parse, the largest input, took 0.008 s. The whole replay is expected under 5 s for all three
arms. No subset is needed.
