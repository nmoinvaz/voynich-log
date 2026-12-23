# T1249 · Replay of T882

Issue #852. Rule as filed in the issue and in T1249's row of `tasks.csv`.

## Scope

T882 has one script, `scripts/t882_gate.py`, with its own seed, 882. The full replay runs; no subset.
It writes `margins.csv`, `coverage.csv`, `gate.csv` and `trials.csv`. T882 stopped at its power check,
so no observed position count exists and none is computed here.

## Run time

A probe imported the script and ran only its `fixture()` step: import 0.13 s, fixture under 0.001 s.
The full script is expected to finish in under 1 minute.

## Commands

Run from the worktree root, one process at a time.

```sh
# 1. committed script unchanged; --verify compares with results/t882 and writes nothing; expect exit 2
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t882_gate.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl --verify
# 2. copy that writes to results/t1249/replay; expect exit 2
mkdir -p results/t1249/replay
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1249_t882_gate.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
# 3. T882's broken-fixture check; expect exit 1 at "second slot and bench"
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t882_gate.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl \
  --verify --mutate=slot
# 4. compare
nice -n 10 python3.14 -I -B scripts/t1249_compare.py
```

## Changed copies

- `scripts/t1249_t882_gate.py`: `scripts/t882_gate.py` with one line changed, `OUT` from
  `results/t882` to `results/t1249/replay`.
- `scripts/t1249_compare.py`: new; compares only.

`--verify` is added to commands 1 and 3 so the committed script cannot write over `results/t882`.

## Decisive numbers

The four CSV files byte for byte. The numbers in `results/t882/README.md`, its `plan.md` margin hashes,
F965 and T882's row in `tasks.csv`. Command 1's exit code 2.

The script computes no drift, so no hash-seed exception applies.

## Inputs

No script calls the solver. Solver source is at `73d38a1c`; `VOYNICH_APPROX` is unset.

`~/Source/voynich-research` at `816e49d`, with `voynich_20261028/data` clean:

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

None of the imported scripts has changed since T882's results commit, `61872e0a`.
