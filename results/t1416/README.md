# T1416: recount of T079 and T080

## Verdict: supported

All six Voynich values and all eight calls follow from the reviewed rules, under the
loader that ran when they were logged (letters inside `{...}` deleted). Both
findings stay undecided. No deciding row fails.

| Value | Logged | Recount | Tolerance | Committed loader |
|---|---:|---:|---:|---:|
| raw A | +0.112 | +0.1123 | exact | +0.1127 |
| raw B | +0.139 | +0.1391 | exact | +0.1404 |
| excess A | +0.054 | +0.0511 | 0.0091 | +0.0543 |
| excess B | +0.082 | +0.0771 | 0.0073 | +0.0813 |
| near removed A | +0.048 | +0.0456 | 0.0107 | +0.0473 |
| near removed B | +0.073 | +0.0682 | 0.0073 | +0.0732 |

Recount and committed-loader columns use shuffle seed 1416 and 20 draws. The code
runs 20 draws, as the plan assumed. With the code's own seeds the deleted-brace
loader prints all six logged values.

## The loader matters

The committed `scripts/vx.py` keeps brace letters. Run today, the reviewed scripts
no longer print the logged values (`t079_committed.txt`, `t080_committed.txt`):

| Value | Logged | Committed scripts today | Where logged |
|---|---:|---:|---|
| raw A | +0.112 | +0.113 | results/t079.md:3, results/t080.md:3 |
| raw B | +0.139 | +0.140 | results/t079.md:4, results/t080.md:4 |
| excess A | +0.054 | +0.053 | results/t080.md:3 |
| excess B | +0.082 | +0.079 | results/t080.md:4 |
| near removed A | +0.048 | +0.046 | results/t080.md:3 |
| near removed B | +0.073 | +0.070 | results/t080.md:4 |

The calls are the same under both loaders. T796 did not rerun F076 or F077.

## Blind pass

`blind.csv` was committed before the reviewed code was read. It kept brace letters,
included the rosettes page and measured edit distance on glyph units.

| Value | Kept braces | Deleted braces |
|---|---:|---:|
| raw A | +0.1127 | +0.1123 |
| raw B | +0.1401 | +0.1388 |
| excess A | +0.0543 | +0.0511 |
| excess B | +0.0791 | +0.0778 |
| near removed A | +0.0411 | +0.0390 |
| near removed B | +0.0713 | +0.0693 |

## Exploratory, after results

With 1,000 draws and the deleted-brace loader (`values.csv`):

| Value | 20 draws, logged | 1,000 draws |
|---|---:|---:|
| excess A | +0.054 | +0.0544 |
| excess B | +0.082 | +0.0795 |
| near removed A | +0.048 | +0.0475 |
| near removed B | +0.073 | +0.0706 |

A stays under the 0.05 bar and B stays over it.

## Text slips and notes

- `results/t080.md:1` and `:3-7`: the Pairs column is empty in every row. The code
  prints it blank (`scripts/t080_len_local.py:29` and `:35`).
- F077 says "about half" of the raw correlation is line and page mix. From the logged
  values that is 52% in A and 41% in B.

## Unstated steps

See `unstated.csv`; per-step effects are in `effects.csv`.

## Scope

The language and Timm rows are taken as printed and not checked.

## Runs

From the repository root, with Python 3.14 and `nice -n 10`:

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1416_recount.py results/t1416/blind.csv` | 0 |
| `python3.14 -I -B scripts/t1416_judge.py results/t1416` | 0 |
| `python3.14 -I -B scripts/t1416_effects.py results/t1416/effects.csv` | 0 |
| `python3.14 -I -B scripts/t079_len_rhythm.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl` | 0 |
| `python3.14 -I -B scripts/t080_len_local.py` with the same four arguments | 0 |

Each of the three recount scripts ran twice with byte-identical output (`cmp`).
