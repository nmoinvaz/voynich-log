# T1252 plan: replay of T976 (#855)

The rule is the one in #855. Full replay, no subset: every step T976 ran.

## Code and data

- `scripts/t976_run.py`, unchanged from T976's plan commit ab11f90c. Its imports (`t951_run`, `t859_surprisal`, `t865_alternation`, `t884_reader`, `t848_brevity`) and `results/t951/explore.csv` are also unchanged since then. No wrapper or patched copy.
- None of these imports `t156_161.py`, and T976 has no drift values.
- The solver is not called and was not built. `git log -1 --format=%h -- solver`: 73d38a1c.
- Data: `~/Source/voynich-log/dl/ivtff/`
  - ZL3b-n.txt sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
  - IT2a-n.txt sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
- Host: the macmini (arm64), where T976's own run was made. Python 3.14.10, numpy 2.5.5, numba 0.68.1.

## Commands

One process at nice 10. `plan.md` and `plan.sha256` of T976 are copied into the output folder, since the script checks them there.

```
mkdir -p results/t1252/replay
cp results/t976/plan.md results/t976/plan.sha256 results/t1252/replay/
run="nice -n 10 uv run -q --no-project --python 3.14 --with numpy==2.5.5 --with numba==0.68.1 python -I -B scripts/t976_run.py"
$run ~/Source/voynich-log/dl results/t1252/replay gate  > results/t1252/replay/gate.log 2>&1
$run ~/Source/voynich-log/dl results/t1252/replay score > results/t1252/replay/score.log 2>&1
```

## Run time

Timed step, ZL3b, values not printed: one model fit 5.7 s, one truth text (refit and 99 plants) 9.9 s. The gate has 80 truth texts, so about 15 to 20 min in all. This is under 1 hour.

## Compared

- Decisive: `gate_summary.csv` (12 rows), `gate.csv` (80 rows) and `verdict.txt`, by value and byte for byte. F1175's power 6 and 9 of 20, its bar of 16, and the passes of the fit, share, sweep and false-alarm gates.
- Also checked: the derived numbers in T976's README and the sampler check's total variation.
- Not decisive: F1175's figures from the dh170 rerun (11 and 12 of 20, 5 of 12 rows changed). That was an x86 host, and T976 records that its plant draws differ from the macmini's. This replay does not rerun it.
- Not run: `beside`. T976 never ran it, so it has no numbers to compare.
