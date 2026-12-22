# T922 · Stability of the word assigned above a line

**Refuted.** Both B readings exceed the 5% limit. Most changes happen at
an exact tie in the original one-glyph model. This census tests a layout
assumption. It does not measure the space on the page or rescore any echo.

| Reading | Section | Eligible | Moved | Share | Of moved, tied at one | Return to index | Other move | Newly outside |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | B | 7,989 | 1,294 | 16.20% | 1,039 | 378 | 916 | 0 |
| IT2a | B | 7,686 | 1,142 | 14.86% | 978 | 378 | 764 | 1 |
| ZL3b | A | 2,523 | 398 | 15.77% | 330 | 140 | 258 | 2 |
| IT2a | A | 2,264 | 331 | 14.62% | 290 | 123 | 208 | 0 |

B decides. A is descriptive. [Full counts](summary.csv) include the two
endpoints separately, [page counts](pages.csv) retain local denominators,
and the [call](call.csv) uses integer comparisons. Each unit is one
noninitial, nonfinal lower word with two distinct partners at width one.
The denominator never changes. An upper index change counts even when
the new token has the same spelling. No partner becomes undefined.

“Return to index” means some width selects the upper word with the same
ordinal position as the lower word. “Other move” means a new upper position
different from that ordinal position. No unit had both kinds of move.
“Newly outside” is a separate span check. A lower start can reach or pass
the modeled upper line end and still select the same last word.

## Why exact ties matter

Let L and U be the lengths before lower word k and upper word j, excluding
spaces. Both indices start at zero. For space width w, the difference of
their starts is L − U + (k − j)w. At equal indices the space terms cancel
exactly. A lower start to the left of upper word k therefore stays to its
left at every width. It cannot return to the index partner.

A return from the right requires crossing the start of upper word k+1.
That difference has slope −1 and an integer intercept. Within the tested
range the crossing can only occur at width one. T768 assigns a tie to the
word that starts there. A small increase in width then selects word k.
The code checks every return against this prediction.

For every native tie with distinct indices, the slope is nonzero. A
sufficiently small change on one side therefore changes the selected
position. Even without choosing the endpoints of our range, those exact
ties explain most moves. This does not show which upper word is closer in
the manuscript image.

## Coverage and checks

The [plan](plan.md), [synthetic fixtures](fixtures.csv) and [native gate](gate.csv)
were committed at 58a203a9. The original pair and filtered rows match in
order, including every native index. The T768 reader and its paragraph and
gap selectors are shared. The alternative position calculation uses integer
prefix lengths. The independent toy walk subtracts consecutive word spans.
A shifted boundary fails the exact tie. All original exclusions stay fixed.

The census checks both endpoints, every rational start crossing and one
interior point between consecutive cuts. It also checks width one and
upper-end crossings. Between cuts every comparison has constant sign.
The endpoint range of reachable indices agrees with the exhaustive set
for every unit. This covers the continuous interval from 1/2 to 3/2,
holding glyph lengths fixed and using one common width throughout.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t922_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t922_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t922_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=shift
```
