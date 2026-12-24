# T1792: copying scribe with a junction step

**Verdict: control-failed.** The planted combined target in Currier B (beta 2, c 1, seed 98) came out refuted, so no model was held against the manuscript. The hypothesis is untested.

Rule: [plan.md](plan.md). Tables: [tables.md](tables.md), [spread.md](spread.md). Data: [gate.json](gate.json).

![Held-out misses for each planted target](gate.svg)

## Gate (Currier B, deciding)

M is the number of the 13 test traits missed. Supported needs M_comb ≤ min(M_copy, M_junc) − 2.

| control | target (beta, c) | M comb / copy / junc | reading | bar | result |
|---|---|---|---|---|---|
| positive: combined | (2, 1) | 3 / 7 / 2 | refuted | supported (M_comb ≤ 0) | **failed** |
| negative: copying only | (0, 1) | 4 / 1 / 7 | refuted | not supported | passed |
| negative: junction only | (2, 0) | 4 / 7 / 0 | refuted | not supported | passed |

## Why the positive control failed

| picked model | (beta, c) | tune misses, seeds 1 to 3 | test traits missed |
|---|---|---:|---|
| combined | (3, 1) | 0.33 | `suites_repetees_rapport`, `sc:R`, `sc:edge` |
| copying only | (0, 1) | 7.00 | 7 traits |
| junction only | (2, 0) | 4.67 | `types_par_mot`, `sc:near` |

- Tuning took beta 3 for a beta 2 target. The true cell's tune misses were 0.67 against 0.33. The picked model then missed `sc:edge` and `sc:R`. The true cell was not picked, so its test misses were not computed.
- Junction only missed just 2 test traits, so support needed a combined model that missed none.
- The seed-99 forecast read the same target as supported (0 / 8 / 6). The seed-98 target reads refuted (3 / 7 / 2). One target draw does not settle what the rule does.

## Currier A (beside, not deciding)

| target | M comb / copy / junc | reading |
|---|---|---|
| combined (2, 1) | 4 / 7 / 4 | refuted |
| copying only (0, 1) | 6 / 2 / 9 | refuted |
| junction only (2, 0) | 3 / 9 / 1 | refuted |

## Hash seeds

The plan's two runs, seeds 0 and 1, were **not byte-identical**. Seeds 2 to 4 were then run.

- 242 values differ between the five `gate.json` files. All are `sc:drift` rho or p.
- `gate.txt` is identical in all five. So are the fits, picks, miss counts and readings for B and A under seed 0 and seed 1.
- Rho moves by at most .00036 in B and .00062 in A. P moves by at most .015. No text's drift verdict flips.
- Cause: `js` in `scripts/t156_161.py` sums over `set(a) | set(b)`. Equal page distances can differ in the last bit, and `drift` then ranks them differently.
- `sens_ordre` also depends on the hash seed, as the plan said. Its values were fixed by child processes. It moves by at most .0036 in B and .0065 in A.
- Under the five `sens_ordre` seeds every B reading holds, though the combined target's count is 4 / 7 / 2 under seeds 1 to 4. A's combined target reads undecided under seed 3 and refuted under the other four.

## Commands

All under `nice -n 10`, Python 3.14, 2 workers.

| command | exit |
|---|---:|
| `git diff faf679ab -- scripts/copyjunction.py` (empty) | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1792_run.py selftest results/t1792` | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1792_run.py gate results/t1792` | 0 |
| `env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1792_run.py gate <scratch>/h1` | 0 |
| `cmp` of the two `gate.json` | 1 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1792_seeds.py <scratch>` (seeds 2 to 4) | 0 |
| `python3.14 -B -s scripts/t1792_tables.py` | 0 |
| `python3.14 -B -s scripts/t1792_graph.py gate` | 0 |

The `manuscript` step was not run.

## What the plan got wrong

- **Set order.** It named only `sens_ordre` as hash-dependent. `sc:drift` is too.
  - Strict reading: the byte-identity check fails.
  - Reading-level: every match, pick, miss count and reading agrees.
  - The verdict is control-failed under both.
- **Rounding.** Nine decimals does not hide the drift differences. They come from rank order, not from the last bit.
- **The S bar.** The issue puts the other bands around the target's values. `copyjunction.match` keeps S at a fixed .25, as the plan noted. On the copying-only target all three models miss S. Dropping it gives 3 / 0 / 6, which reads the same.
