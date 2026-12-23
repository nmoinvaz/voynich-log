# T1136 plan: replay T392 (issue #739)

Written before any T392 run. The rule is in the issue.

## Commands

`scripts/t1136_run.sh`, which runs one after the other, at nice 10:

```
python3.14 -I -B scripts/t392_cv_language.py REPO BIB WORK DL results/t1136/replay/t392.md      > results/t1136/replay/run.log
python3.14 -I -B scripts/t392_explore.py     REPO BIB WORK DL results/t1136/replay/t392_explore.md > results/t1136/replay/explore.log
```

- REPO `~/Source/voynich-research`, BIB `~/Source/voynich-log/dl/bible-corpus/bibles`, DL `~/Source/voynich-log/dl`, WORK a temporary folder.
- Each log gets `exit <code>` appended, as T392's logs have.
- Seed 392 is set in the script. No numpy, no solver call.

## Data

| File | sha256 or commit |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| bible-corpus | commit 44e5fca, 108 XML files |

bible-corpus was fetched on 2026-12-22, after T392 ran (2026-12-20). T392 records no corpus commit.

## Run time

One language (load, two profiles, one coded split) takes 0.5 s (`scripts/t1136_time.py`). Both scripts over 108 files should take a few minutes. Full replay, no subset.

## Comparison

cmp `t392.md`, `t392_explore.md`, `run.log`, `explore.log` against `results/t392/`. Check every number in the F408 row and in T392's tasks.csv row against the replayed files. `-I` leaves the hash seed random, so a float sum over a set could differ in its last bit. The reports print 3 decimals.

## Paths and code

- No old script is changed or patched. New: `scripts/t1136_time.py`, `scripts/t1136_run.sh`, and a compare script.
- Solver built at `73d38a1c` (`git log -1 --format=%h -- solver`), origin/main `1483b259`. Unused.
