# T1244 plan: replay of T830 (issue #847)

Written before the replay.

## Question
Do T830's logged numbers (F917) reproduce when its committed script is rerun unchanged?

## Script
`scripts/t830_turnkind.py`, unchanged, no wrapper and no patched copy.
T830's plan also names `scripts/t830_graph.py`; no such file was committed, and T830 has no graph.
The script does not call the solver and does not import `t156_161.py`, so there is no drift value
and no hash-seed dependence. Solver commit at plan time, for the record: 73d38a1c (not built).

## Inputs
`REPO` = `~/Source/voynich-research` (data commit 816e49d, 2026-12-16, clean).
`DL` = `~/Source/voynich-log/dl`.
The T795 texts are read from the worktree's `results/t795/texts`.

| file | sha256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| dl/bible/Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

## Commands
From the worktree root, one process at a time, in this order. Python 3.14.10, numpy 2.5.5.

```
for STEP in reader gates gatesnull controls; do
  nice -n 10 uv run -q --no-project --with numpy --python 3.14 python -I -B \
    scripts/t830_turnkind.py ~/Source/voynich-research ~/Source/voynich-log/dl \
    results/t1244/replay $STEP > results/t1244/replay/logs/$STEP.log 2>&1
done
```

`score` is not run. T830 did not run it: its gate failed, so no manuscript Delta exists to compare,
and running it could only either refuse or compute a new manuscript number.

## Run time
Measured with `COPIES` set to 20 instead of 1,000, output discarded unread:
gates 0.05 s, gatesnull 0.03 s, controls 0.13 s.
Full run expected under 1 minute, so the whole replay runs with no subset.

## Compared
- `gates.csv`, `gates_null.csv`, `controls.csv`: `cmp` against `results/t830/`.
- `reader.log`, `gates.log`, `gatesnull.log`, `controls.log`: `cmp` against `results/t830/logs/`.
- `results/t830/plan.sha256` against the sha256 of `results/t830/plan.md`.
- Every number in the F917 row of `findings.csv`.

Decisive: gate calls, control calls, unit counts, and the reader counts.

## Rule
As in issue #847: supported if every decisive number reproduces exactly; refuted if one differs;
undecided if the script cannot run.
