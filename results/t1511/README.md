# T1511: recount of T639

**Supported.** 65 of 65 deciding rows match, and 9 of 9 others. Under the
reviewed code's conventions the recount gives T639's control table exactly, all
eight rows. The controls fail, so the manuscript is not scored.

| Reading | Section | Expected q above ch | Target | R1 /20 | R2 /20 | Both /20 | Clustering called ordered /20 |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | A | 14.228 | 28 | 6 | 3 | 2 | 0 |
| ZL3b | B | 10.890 | 22 | 7 | 1 | 1 | 0 |
| IT2a | A | 13.531 | 27 | 5 | 2 | 1 | 0 |
| IT2a | B | 10.517 | 21 | 6 | 3 | 0 | 0 |

The exact match comes from following the code's draw order with the same seed.
It is a replay of the rule on independent code, not an independent sample.
The draw-order and null choices below move counts inside their tolerances.

## Blind pass

Committed before reading any script body ([blind.txt](blind.txt)). Read before
it: the files and rows listed in [plan.md](plan.md), and only the module
docstrings of the t639, t636, t635, t586 and t637 scripts, which state no rule.

| Reading | Section | Expected | Target | R1 | R2 | Both |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | A | 13.216 | 26 | 15 | 2 | 2 |
| ZL3b | B | 11.207 | 22 | 5 | 2 | 0 |
| IT2a | A | 13.593 | 27 | 8 | 3 | 1 |
| IT2a | B | 10.198 | 20 | 2 | 2 | 1 |

Expected counts and targets did not match, because the line opening and
paragraph rules are not in the reports read. The outcome was already the same:
control-failed, with no clustering text called ordered.

The loader is the committed one and keeps letters inside `{...}`. No older
loader was needed.

## Unstated steps

[unstated.csv](unstated.csv) lists them, [toggles.txt](toggles.txt) gives each
reverted alone. None of them brings any ordered cell near 18 of 20.

## Files read after the blind pass

scripts/t639_direction.py, t636_roles.py, t635_adjacent.py, t586_openings.py and
the loaders they import. T639's script reproduces results/t639/tables.md byte
for byte (exit 1 by design). Its `--mutate=weight`, `self` and `tail` runs each
stop with exit 1.

## Runs

From the worktree root, with `D=~/Source/voynich-log/dl/ivtff`:

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1511_recount.py $D` (twice, cmp equal) | 0 |
| `env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s scripts/t1511_recount.py $D`, K 0 to 4 (all equal) | 0 |
| `... t1511_recount.py $D --revert=all` (equals blind.txt) | 0 |
| `... t1511_recount.py $D --revert=STEP` (toggles.txt) | 0 |
| `... t1511_recount.py $D --seed=K`, K 1 to 5 (exploratory) | 0 |
| `python3.14 -I -B scripts/t1511_checks.py results/t1511/recount.txt results/t1511/checks.csv` (twice, cmp equal) | 0 |
| `python3.14 -I -B scripts/t1511_size.py $D` (exploratory) | 0 |
| `uv run --no-project --with numpy python -I -B scripts/t639_direction.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl` | 1 |

The checks script also enumerates all 960 restricted orders of a two-paragraph
page and matches the expectations. Counting ties without the 1e-12 allowance
leaves the recount unchanged.

## Exploratory, after the results

Seeds 1 to 5 ([exploratory_seeds.txt](exploratory_seeds.txt)):

| Reading | Section | R1 /20 | R2 /20 | Both /20 |
|---|---|---:|---:|---:|
| ZL3b | A | 7-15 | 3-7 | 0-4 |
| ZL3b | B | 2-7 | 1-3 | 0-1 |
| IT2a | A | 8-11 | 3-8 | 1-4 |
| IT2a | B | 1-7 | 0-4 | 0-1 |

No clustering text was called ordered at any seed.

Plant raised to the manuscript's own q above ch count, seed 639
([exploratory_size.txt](exploratory_size.txt)):

| Reading | Section | Target | R1 /20 | R2 /20 | Both /20 |
|---|---|---:|---:|---:|---:|
| ZL3b | A | 32 | 14 | 9 | 6 |
| ZL3b | B | 31 | 13 | 1 | 0 |
| IT2a | A | 31 | 14 | 9 | 5 |
| IT2a | B | 31 | 16 | 8 | 6 |

The bar of 18 is still missed in every cell.

## Text slips

No number in results/t639/ is wrong.

- tasks.csv:640 (the T639 row) calls O/E 2 "the manuscript's size".
  results/t636/README.md:33-34 gives 2.249 to 2.948. The plant's targets are 21
  to 28 against 31 or 32 observed. The exploratory run above shows the
  control-failed call also holds at the observed count.
- results/t639/plan.md does not say that only numbered pages are read (fRos is
  dropped), nor that ordered plants are scored against shuffles of the
  manuscript's lines.
