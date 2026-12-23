# T1261: recount of T622

**Verdict: supported.** Under the reviewed code's convention for the steps T622's plan leaves open,
all 536 rows of checks.csv pass: exact counts and excesses match and every draw-based value is
within 3 Monte Carlo standard errors. No failing case.

The result is fragile to how E1 is cross-fitted (exploratory, below). The verdict says the numbers
follow from the reviewed reading, not that the effect is robust.

| Reading | Class | Eligible | Selected | Excess per 1,000 | p (T622 / recount) |
|---|---|---:|---:|---:|---|
| ZL | one-off | 1261 | 63 | 26.919 | .006 / .005 |
| ZL | 2-4 | 1222 | 61 | 8.711 | .151 / .137 |
| IT2a | one-off | 1290 | 64 | 24.501 | .006 / .004 |
| IT2a | 2-4 | 1231 | 62 | 6.283 | .192 / .183 |

| Planted share | Reading | Concentrated (T622 / recount) | Even (T622 / recount) |
|---|---|---|---|
| 3% | ZL | 20 / 20 | 0 / 1 |
| 3% | IT2a | 20 / 20 | 0 / 0 |
| 1% | ZL | 17 / 18 | 0 / 0 |
| 1% | IT2a | 16 / 18 | 1 / 0 |

Inserted, eligible and selected counts match on all 160 rows of controls.tsv. No equal scores
straddle the top-5% cutoff under the reviewed convention, so the excess does not depend on tie draws.

## Blind recount

Committed and pushed before any reviewed code was opened (blind.tsv, commit e21c48e8). It did not
match: ZL 1254 eligible, excess 12.6, p .095; IT2a 1287, 1.7, p .380. Unstated steps explain the
difference (unstated.csv, effects.tsv).

## Exploratory: the split used to cross-fit E1

Not part of the fixed rule, and chosen after seeing the results. The reviewed code scores each
paragraph from junction tables of the paragraphs with the other index parity. folds.tsv keeps the
reviewed reading and changes only that split.

| Split | ZL excess, p | IT2a excess, p |
|---|---|---|
| index parity (T622) | 26.9, .005 | 24.5, .004 |
| none (tables from all paragraphs) | 10.5, .085 | 14.0, .046 |

Over 200 random halvings:

| Measure | ZL | IT2a |
|---|---:|---:|
| median excess | 16.0 | 20.0 |
| lowest excess | -1.7 | 7.0 |
| highest excess | 53.3 | 40.5 |
| splits passing the flag (excess > 0, p < .01) | 34 | 61 |
| splits reaching T622's excess | 20 | 48 |

Both readings pass together in 7 of 200 splits.

## What ran

From the repository root, data in ~/Source/voynich-log/dl (the IVTFF files there are identical by
SHA-256 to the copies T622's script reads in ~/Source/voynich-research). Each command exited 0 and
each recount table was byte-identical on a second run.

```sh
DL="$HOME/Source/voynich-log/dl"
run() { nice -n 10 python3 -I -B scripts/t1261_recount.py "$DL" "$@"; }
run > results/t1261/blind.tsv
run --reviewed > results/t1261/recount.tsv
run --effects > results/t1261/effects.tsv
run --folds > results/t1261/folds.tsv
python3 -I -B scripts/t1261_checks.py results/t1261/recount.tsv > results/t1261/checks.csv
```

After the blind commit, T622's script was also run once with `--mutate=swap-arms`:

```sh
nice -n 10 python3 -I -B scripts/t622_pages.py ~/Source/voynich-research "$DL/bible" scripts "$DL" \
    --mutate=swap-arms
```

It exited 1 with "Control failed. No manuscript results.", as intended, and its standard output was
byte-identical to results/t622/controls.tsv. Its manuscript estimates were not rerun.

## Text slips

No wrong number found. One omission: results/t622/t622.md:24 and results/t622/plan.md:9-10 do not
say that E1 is scored from tables of the other half of the paragraphs, on which the result depends.
