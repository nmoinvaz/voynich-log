# T1251 plan (#854): replay T932

Committed before any run.

Question: do T932's logged numbers (F1019) reproduce when its committed scripts are rerun unchanged?

## Commands

From the worktree root: `bash scripts/t1251_run.sh`. It runs, with `DL=~/Source/voynich-log/dl`,
`REPO=~/Source/voynich-research` and `OUT=results/t1251/replay`:

```
t932_run.py DL REPO OUT gate      # beside posthoc
t932_posthoc.py DL OUT            # beside gate
t932_run.py DL REPO OUT score     # after both; T932 wrote control-failed and exited 1
```

Each runs as `nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B`, one BLAS
thread, at most 2 processes. Python 3.14.10, numpy 2.5.5.

T932's `beside` step is not run: T932 did not run it, and it refuses after a failed gate.

## Wrapper

`scripts/t1251_run.sh`. No old script is patched.

* It copies `results/t932/plan.md` and `plan.sha256` into `OUT`, which `score` reads there.
* It runs `score` only if the replayed `gate.csv` is byte-identical. A differing gate already means
  refuted.
* It replaces the home folder with `~` in the logs.

## Run time

One control text (Latin Bible, offset 0: read, slope, 300 redraws) took 0.20 s. No value was
printed. The gate has 63 texts and the post hoc has 100, so the whole replay is under 5 minutes.
No subset.

## Compared

* `cmp` of counts.csv, controls.csv, gate.csv, posthoc.csv and verdict.txt against `results/t932/`.
* Every number in T932's README.md and in the F1019 row.
* The post hoc summary line is printed only; its numbers are checked against the README.

## Inputs

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| naibbe_ciphertext.txt | 0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60 |

Bibles come from `dl/bible-corpus/bibles`. Timm's texts are `results/t795/texts`.

## Solver and hash seed

No T932 script calls the solver or imports `t156_161.py`. Solver commit: 73d38a1c, built at task
start. `VOYNICH_APPROX` is unset. No drift values are involved.
