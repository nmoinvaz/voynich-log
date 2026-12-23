# T1245 replay plan (T846)

Written before any replay run. Rule as in the tasks.csv row T1245 and issue 848.

## Commands

From the worktree root, with TREE an empty temporary folder:

```sh
scripts/t1245_run.sh $TREE                 # full gate, writes $TREE/results/t846
scripts/t1245_run.sh $TREE --verify        # documented replay command
scripts/t1245_run.sh $TREE --mutate=page   # documented intentional failure
```

The wrapper copies scripts/ unchanged into TREE and links every results folder except t846.
It then runs t846_gate.py with the arguments in results/t846/README.md.
Seeds are the script's own (PCG64, [846, ...]). Expected exit: nonzero, `ValueError: untestable`.

## Inputs

| Item | Value |
|---|---|
| Ledger commit | 3c7d6865 |
| Research checkout | 816e49d8 |
| Python / numpy | 3.14 / 2.5.5 |
| Solver | not used |

No multiprocessing pool, no js() drift, no decoding.

## Run time

One plant trial (999 shuffles) took 7 to 21 ms per cell. Imports, panels and membership
brought that step to 0.9 s. The full 800 trials should take under 1 minute.
The full replay runs; no subset. Time cap 30 minutes.

## Compared

Every CSV in results/t846 by bytes, every number in results/t846/README.md and plan.md,
and the findings row F932.
