# T1106 plan: replay T806

Committed before any replay run. The rule is the filed one (issue #709).

## Inputs

| Text | File in ~/Source/voynich-log/dl/ivtff | sha256, same as results/t806/plan.md |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

No solver is called. For the record, `solver/` is at 73d38a1c.

## Commands

All from the worktree, one process, `scripts/t1106_run.sh`, which sets `OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1` and runs in order:

```
bash scripts/t806_run.sh fixture results/t1106/replay
bash scripts/t806_run.sh gate    results/t1106/replay
bash scripts/t806_run.sh placebo results/t1106/replay
bash scripts/t806_run.sh score   results/t1106/replay
uv run -q --python python3.14 python -I -B scripts/t1106_graph.py
```

`t806_run.sh` and `t806_tie.py` run unchanged; the script already takes the output folder and uses nice -n 10 and Random(806).

`scripts/t1106_graph.py` is `t806_graph.py` with one line changed by sed: the folder it reads and writes is `results/t1106/replay`.

## Run time

One gate test on exchanged words (ZL B, 999 draws) took 0.14 s (`scripts/t1106_time.py`; no real neighbor order is read). The gate is 2,800 such tests plus weight pilots and 400 split layouts, about 10 min. All steps are under 20 min, so the whole of T806 is replayed, with no subset.

## What is compared

- fixture.json, gate.json, placebo.json, score.json: cmp, then every JSON value.
- t806.svg: cmp. The footnote names the machine and macOS version, which may differ.
- Every number in README.md and in the F901 row against the replayed JSON.
- ZL's 1,634 doubtful spaces in B (8.0% of separators) has no committed script. It is recounted by `scripts/t1106_compare.py`, beside, not decisive.
- The amendment pilot numbers in plan.md and in the tasks.csv row came from a pilot that was not committed. They cannot be replayed and are listed as not checked. None is in the verdict.

Decisive: the gate calls, the placebo p values, and B's E1, D, L and p values in both files, with the pair counts.
