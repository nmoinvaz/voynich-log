# T1044 plan: replay T432

Run from the root of the worktree (`~/Source/voynich-log-wt/replay/t1044`). `REPO` is `~/Source/voynich-research`.
The scripts read only `REPO/voynich_20261028/data/{ZL3b-n,IT2a-n}.txt`; the `BIBLES`, `WORK` and `DL` arguments are unused.
Seeds are fixed in the scripts (432 and 4322). The scripts run unchanged; no wrapper or patched copy is needed (no multiprocessing).

```sh
R=results/t1044/replay
nice -n 10 uv run -q --no-project python -I -B scripts/t432_zodiac_count.py ~/Source/voynich-research unused unused unused $R/t432.md > $R/t432.log 2>&1; echo "exit $?" >> $R/t432.log
nice -n 10 uv run -q --no-project python -I -B scripts/t432b_zodiac_checks.py ~/Source/voynich-research unused unused unused $R/t432b.md > $R/t432b.log 2>&1; echo "exit $?" >> $R/t432b.log
```

## Expected time

200 shuffles of the glyph statistic on ZL took 0.97 s (load average about 270). T432 needs about 80,000 and T432b about 40,000,
so about 10 minutes in all. This is under 1 hour: full replay, no subset. Time cap: 1 hour per script.

## Data SHA-256

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Compared

All lines of `results/t432/t432.md`, `t432b.md` and `t432.log` (`cmp`), and every number in the F488 row of `findings.csv`.
Verdict by the rule in issue #647.
