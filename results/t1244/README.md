# T1244: does T830 reproduce on a replay of its own scripts?

Verdict: **supported.** `scripts/t830_turnkind.py`, run unchanged on the current data, reproduces every
decisive number. The three CSV files and four logs are byte-identical to T830's. T830 is still untestable by
its gate: the spread-only plant is found in 0 of 1,000 copies in both readings.

Issue #847, plan in `plan.md` (committed before the replay). Full scope, no subset. No wrapper or patched
copy. No script failed. The solver is not called, and there is no drift value.

## Compared numbers

Replayed files are in `replay/`.

| Source | Number | T830 | Replay | Match |
|---|---|---|---|---|
| reader.log | ZL3b transitions, exact, one-edit | 225, 5, 25 | 225, 5, 25 | yes |
| reader.log | IT2a transitions, exact, one-edit | 224, 6, 24 | 224, 6, 24 | yes |
| reader.log | quire joins, ZL3b and IT2a | 17, 17 | 17, 17 | yes |
| reader.log | within-quire, ZL3b and IT2a | 208, 207 | 208, 207 | yes |
| reader.log, F917 | flips, ZL3b and IT2a | 92, 91 | 92, 91 | yes |
| reader.log, F917 | spreads, ZL3b and IT2a | 75, 75 | 75, 75 | yes |
| reader.log | other (foldout, multi-panel), ZL3b and IT2a | 41, 41 | 41, 41 | yes |
| gates.csv | units, ZL3b and IT2a | 167, 166 | 167, 166 | yes |
| gates.csv, F917 | flip-only plant of 1,000, ZL3b and IT2a (bar 800) | 1000, 1000 | 1000, 1000 | yes |
| gates.csv, F917 | spread-only plant of 1,000, ZL3b and IT2a (bar 800) | 0, 0 | 0, 0 | yes |
| gates.csv, F917 | scrambles of 1,000, ZL3b and IT2a (bar 70) | 34, 24 | 34, 24 | yes |
| gates.csv, F917 | swap exact, ZL3b and IT2a | 1, 1 | 1, 1 | yes |
| gates_null.csv, F917 | relabeled flip plant of 1,000, ZL3b and IT2a | 456, 559 | 456, 559 | yes |
| gates_null.csv, F917 | relabeled spread plant of 1,000, ZL3b and IT2a | 572, 393 | 572, 393 | yes |
| controls.csv | Timm pool transitions | 2692 | 2692 | yes |
| controls.csv, F917 | Timm calls of 1,000, ZL3b and IT2a (bar 70) | 40, 30 | 40, 30 | yes |
| controls.csv | Latin pool transitions | 477 | 477 | yes |
| controls.csv, F917 | Latin calls of 1,000 (bar 70) | 11 | 11 | yes |
| controls.csv, F917 | Latin flip plant of 1,000 (bar 800) | 839 | 839 | yes |
| plan.sha256 | sha256 of T830's `plan.md` | 4b19c615... | 4b19c615... | yes |
| F917 | manuscript Delta computed | none (no `scores.csv`) | none | yes |

Decisive differences: 0.

## F917's "about 20 matches"

No T830 script prints this number, so it is not part of the replay. `scripts/t1244_pooled.py` counts the
matches over T830's units with no split by kind: 22 of 167 in ZL3b and 20 of 166 in IT2a (`pooled.log`).
It was added after the plan and does not enter the verdict. F917's "about 20 points" is a judgment and was
not checked.

## Not run

- `score`: T830 did not run it, because its gate failed.
- `scripts/t830_graph.py`: T830's plan names it, but no such file was committed.

## Commands and exit codes

From the worktree root, one process at a time. Python 3.14.10, numpy 2.5.5.

```
PY="nice -n 10 uv run -q --no-project --with numpy --python 3.14 python -I -B"
$PY scripts/t830_turnkind.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1244/replay STEP \
  > results/t1244/replay/logs/STEP.log 2>&1
$PY scripts/t1244_pooled.py ~/Source/voynich-research > results/t1244/pooled.log 2>&1
```

| Command | Exit | Wall time (s) |
|---|---|---|
| STEP = reader | 0 | 0.1 |
| STEP = gates | 0 | 2.2 |
| STEP = gatesnull | 0 | 1.5 |
| STEP = controls | 0 | 1.7 |
| `cmp` of 3 CSVs and 4 logs against `results/t830/` | 0 | |
| `shasum -a 256 -c plan.sha256` in `results/t830/` | 0 | |
| `t1244_pooled.py` | 0 | |

The first run of `t1244_pooled.py` used plain `python3.14` and exited 1 for lack of numpy.

No replayed file is over 100 kB, so there is no `texts.sha256`.
