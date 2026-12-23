# T1235 plan: replay T802 on its own committed scripts (written before any run of the audit)

Rule: issue #838. Replay of F904. Runner voynich-macmini-i480-me, branch runs/i838-t1235 from origin/main a82cd421.

## Scope

The full replay. T802 is one code audit (`scripts/t802_audit.py`) with no seeds, no score, no solver and no drift, so no subset.

Timed step (`scripts/t1235_time.py`: imports plus one IT2a load, no result printed): 0.07 s. Expected: the audit under 2 s, the whole replay under 1 minute. 1 process at nice -n 10.

## Commands (from the worktree root)

```
R=$HOME/Source/voynich-research; D=$HOME/Source/voynich-log/dl
mkdir -p results/t1235/replay
nice -n 10 python3.14 -I -B scripts/t802_audit.py $R $D/bible $PWD/scripts $D $PWD/results/t1235/replay > results/t1235/audit.log 2>&1
for f in items.csv checks.json zl_alone.csv; do cmp results/t802/$f results/t1235/replay/$f; done
nice -n 10 python3.14 -I -B scripts/t1235_compare.py > results/t1235/compare.log 2>&1
```

The arguments are the script's own usage line (`REPO BIBLES SCRIPTS DL OUTDIR`). No old script is patched or copied. `OUTDIR` is the only choice made here.

## Inputs

| Input | sha256 |
|---|---|
| scripts/t802_audit.py | 356743c84057310dcffc8755d89d694067c6966d79df8d48bfb9fdec685f1178 |
| results/t793/alignment.csv | 47c85c24c1fe7157e2eb42613ffc1f84c29fd82b74c1a355582ba0bcd02260b5 |
| results/t793/flagged.csv | 8bfbe7dfefcbceea2be0d201fd7811e54af12c896ce6dfe42263a38e1cbb5170 |
| IT2a-n.txt (dl/ivtff and voynich-research/voynich_20261028/data, same bytes) | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

`results/t1235/modules.txt` lists the modules the audit loads from `scripts/`. None of them, the audit script, or the two T793 files changed between T802's results commit (9a5c1d7b) and a82cd421.

`t156_161.py` is among the loaded modules. The audit computes no drift, so no number here depends on the hash seed.

## Solver

No script calls it. Built anyway in the worktree's `solver/` (standing rule), `git log -1 --format=%h -- solver` = 73d38a1c. `VOYNICH_APPROX` unset.

## What is compared

1. `items.csv`, `checks.json`, `zl_alone.csv`: byte for byte.
2. Every count in `results/t802/README.md`, recomputed from the replayed files and `results/t793/flagged.csv`.
3. Every count and finding list in F904.
4. The paragraph-line counts README calls the same as T797's, against `results/t797/source.json`.

Decisive: the three files, the counts and lists in F904.

## Limit known in advance

The per-item classification (arm, gap source, file:line) is typed into the script. A replay reproduces it by construction and does not check it. The computed parts are the three loaders' first gaps against T793's alignment, T793's change counts and the tallies.
