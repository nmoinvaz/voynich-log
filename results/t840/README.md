# T840 · Why does ZL have more eligible label words?

[Issue 443](https://github.com/nmoinvaz/voynich-log/issues/443) · [Plan](plan.md) ·
[Totals](summary.csv) · [Loci](loci.csv) · [Unmatched labels by page](missing.csv)

**Refuted.** Where both files have the same readable letters, division
gives IT2a more eligible words. The signed ZL minus IT2a difference from
division is −16. The rule required at least +64. The overall ZL surplus
comes from coverage. The fRos panel alone contributes 145 eligible words
on keys absent from the IT2a label sample.

| T409 label keys | Keys | ZL words | IT words | ZL gains | IT gains | Net |
|---|---:|---:|---:|---:|---:|---:|
| Missing on one side | 146 | 156 | 0 | 156 | 0 | +156 |
| Duplicate | 0 | 0 | 0 | 0 | 0 | 0 |
| Empty or unreadable | 38 | 14 | 22 | 7 | 15 | −8 |
| Different readable letters | 199 | 252 | 257 | 5 | 10 | −5 |
| Identical readable letters | 645 | 650 | 666 | 8 | 24 | −16 |
| Total | 1,028 | 1,072 | 945 | 176 | 49 | +127 |

Gains sum the positive word differences per key for each reading. All
unmatched T409 label keys are on the ZL side. Of those, 136 are on fRos.
A key means the page and numeric L locus. An absent key alone cannot say
what text a reader saw or why the records differ. No closer test was run.

## What division changes

At identical letter streams, count nonempty pieces before filtering.
T409 admits only lowercase letter words with at least two glyphs. The
length filter removes five more pieces from ZL than from IT2a. Only the
first row decides. Both other rows are descriptive.

| Sample | Identical keys | Raw difference | Length filter effect | D | All classes net |
|---|---:|---:|---:|---:|---:|
| T409 | 645 | −11 | −5 | −16 | +127 |
| Omit a key with a comma in either cleaned label | 621 | −22 | 0 | −22 | +105 |
| Admit both extra locators | 645 | −11 | −5 | −16 | +128 |

## Checks

The initial gate stopped on two L locator forms outside T409's pattern.
The [clarification](plan.md#locator-clarification-before-comparison) was
committed at `3c942f0c` before any comparison. T409 discards these pieces
at the locator step, before the word filters. See [coverage](coverage.csv).

| Reading | Key | Locator | Raw pieces | Locator loss | T409 kept | Kept if admitted |
|---|---|---|---:|---:|---:|---:|
| ZL3b | fRos.110 | /L0 | 1 | 1 | 0 | 1 |
| IT2a | f89v2.26 | !Lf | 1 | 1 | 0 | 0 |

The [gate](gate.csv) at `a539ff54` reproduced both original inventories
word for word in file order. Self-comparisons had zero net differences
in every class. All [planted cases](trials.csv) passed in both directions
including a reversal of which class supplied the majority. A deliberately
incorrect one-glyph expectation failed. The real partition reconciled
exactly and reversed sign when the readers were exchanged.

A separate check called unedited T409 on each individual locus and grouped
the streams again. It confirmed every primary count and class. It shares
the original locator pattern and cleaning conventions. All CSVs replayed
byte for byte.

## Reproduction

From this worktree's root, use Python with the project's dependencies.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t840_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t840_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t840_check.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

Omit `--verify` to regenerate. On the gate command replace it with
`--mutate=filter` to trigger the intentional failure.
