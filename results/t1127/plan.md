# T1127 plan: replay T406

Script: `scripts/t406_fragments.py`, unchanged, with its own seed (406) and 500 draws. Full replay, no subset.

Command, from the worktree root, one process at nice 10:

```sh
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t406_fragments.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible SCRATCH ~/Source/voynich-log/dl \
  results/t1127/replay/t406.md > results/t1127/replay/run.log 2> results/t1127/replay/err.log
```

SCRATCH is an empty temporary folder. numpy is the only added package.

Expected run time: about 4 minutes (5 draws on ZL took 0.3 s at load average 63, via `scripts/t1127_time.py`). Cap: 30 minutes.

Inputs (sha256), research checkout 816e49d8:

| File | sha256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

No solver is used.

Compare: every number in `results/t406/` (t406.md, run.log, err.log) and in the F430 row of findings.csv.
