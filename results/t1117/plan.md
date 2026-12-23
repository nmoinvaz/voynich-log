# T1117 plan: replay T705

Committed before any replay run. The rule is the filed one (issue #720).

## Inputs

| Text | File in ~/Source/voynich-log/dl/ivtff | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

T705's script `scripts/t705_break.py` and its imports (`t644_position`, `t668_hands`, `t658_screen`) are read from this worktree (origin/main, unchanged since T705's commits). No solver is called. For the record, `git log -1 --format=%h -- solver` is 73d38a1c. Bible texts are not read by this script's gate or score.

## Commands

All from the worktree, written to `results/t1117/replay/`. `scripts/t1117_run.sh` is `scripts/t705_run.sh` with two lines changed by sed: the script and output folders come from the worktree (output `results/t1117/replay`), and `python -P -s -B` is `python -I -B`. Seeds and arguments are T705's own (`PYTHONHASHSEED=0`, `Random(705)`, 10,000 draws, 20 plants), nice -n 10, two processes (ZL3b and IT2a) at a time.

```
bash scripts/t1117_run.sh gate
bash scripts/t1117_run.sh score
bash scripts/t1117_run.sh report
```

T705's `fixture` phase (run inside gate) is also run once alone first, as a check.

## Run time

Measured by `scripts/t1117_time.py`: import 0.13 s, load and break building 0.04 s, 500 exchange draws 0.03 s, fixture 0.2 s. The gate is 10,000 draws plus 20 fresh exchanges and 20 plants per reading, so seconds to a few minutes. The whole of T705 is replayed, with no subset.

## What is compared

- gate_*.json, score_*.json, gate_*.log, score_*.log, report.log and t705.md against results/t705: cmp, then every JSON value. t705.md and report.log depend on notes.md (read from the output folder); the replay folder gets a copy of results/t705/notes.md before report, as T705's report step read it from its own folder.
- Every number in results/t705/t705.md, notes.md and the F788 row against the replayed files.
