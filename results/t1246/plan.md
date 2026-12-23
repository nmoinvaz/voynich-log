# T1246 · Replay of T851 on its committed scripts

[Issue 849](https://github.com/nmoinvaz/voynich-log/issues/849). The issue's rule is fixed.
Written before any replay run. T851 is finding F938.

## Inputs

| Input | Value |
|---|---|
| Ledger commit | 58468603 |
| Solver commit (built, not called) | 73d38a1c |
| T851 result commit | 25b3f3f4 |
| Loaded scripts, `t162_169.md`, `results/t851` since 25b3f3f4 | no change |
| `ZL3b-n.txt` SHA-256 | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc, as in `gate.csv` |
| Python, NumPy | 3.14.10, 2.5.5 |
| Research repository | ~/Source/voynich-research |
| Data | ~/Source/voynich-log/dl |

Seeds are T851's own, `[851, arm, trial, purpose]`, set inside the gate script.

## Commands

From the worktree root:

```sh
sh scripts/t1246_run.sh SCRATCH
python3.14 -I -B scripts/t1246_compare.py
```

The wrapper copies `scripts/` and `results/t162_169.md` into three scratch trees, because the
old scripts write to `results/t851` beside their own parent folder. The scripts are unchanged.
In each tree it runs, with `OPENBLAS_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
`OMP_NUM_THREADS` set to 1 and one process at a time:

```sh
nice -n 10 uv run -q --no-project -p 3.14 --with numpy python -I -B scripts/SCRIPT \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl MODE
```

| Mode | Tree | SCRIPT | MODE | Expected exit |
|---|---|---|---|---:|
| gate | regen | `t851_gate.py` | none | 1, `ValueError: untestable` |
| check | regen | `t851_check.py` | none | 0 |
| verify_gate | verify, holds the committed CSVs | `t851_gate.py` | `--verify` | 1, `ValueError: untestable` |
| verify_check | verify | `t851_check.py` | none | 0 |
| mutate | mutate | `t851_gate.py` | `--mutate=margin` | 1, `fixture margin or pairs` |

## Time and scope

`scripts/t1246_time.py` took 0.11 s to load and 0.006 s for one synthetic trial, printing no
results. Five modes come to under 1 minute. The full replay runs, with no subset.

## Comparison

Every CSV in `results/t851` is compared byte for byte with the regenerated file. Every number
in the T851 README and F938 is compared against the regenerated files. All are decisive.
T851 loads `scripts/t156_161.py` but computes no drift, so no drift rho or p is involved.
