# T890 · Do p and f words on a paragraph's first line sit together?

**Verdict: undecided.** p or f words sit next to each other 12% (ZL) and 13% (IT2a) more often than
each line's counts and the position profile predict. That is below the 15% bar and too far above 0
to refute. t words do the same, more strongly (15% and 18%), so the excess is not special to p and f.

[Issue 493](https://github.com/nmoinvaz/voynich-log/issues/493) · [plan](plan.md) ·
[`scripts/t890_run.py`](../../scripts/t890_run.py)

## Adjacent pairs

| Reading | Words | Lines | Pairs | Expected | O/E | p | Upper bound |
|---|---|---|---|---|---|---|---|
| ZL | p or f | 516 | 291 | 259.95 | 1.12 | .0017 | 1.19 |
| IT2a | p or f | 523 | 302 | 266.41 | 1.13 | .0004 | 1.20 |
| ZL | t | 533 | 241 | 208.87 | 1.15 | .0008 | 1.23 |
| IT2a | t | 550 | 257 | 217.44 | 1.18 | .0001 | 1.26 |
| ZL | k (beside) | 546 | 407 | 388.77 | 1.05 | .073 | 1.10 |
| IT2a | k (beside) | 553 | 428 | 406.96 | 1.05 | .048 | 1.10 |

Supported needed p or f at O/E 1.15 in both. Refuted needed both upper bounds under 1.12. The t
comparison enters the verdict only after the first part passes, so here it is description.

## Beside

| Check | ZL | IT2a |
|---|---|---|
| Commas joined, p or f O/E | 1.14 | 1.13 |
| Commas joined, t O/E | 1.13 | 1.18 |
| p/f pairs across a space, observed / expected | 271 / 232.7 | 295 / 259.4 |
| p/f pairs across a comma, observed / expected | 13 / 20.4 | none |
| p/f pairs across a drawing gap, observed / expected | 7 / 6.9 | 7 / 7.0 |

* Words split in two by a reader do not make the excess. Joining commas does not remove it.
* Drawing gaps hold too few pairs to compare.

Share of words that hold p or f, by fifth of the line after the opener:

| Reading | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| ZL | .20 | .24 | .29 | .27 | .26 |
| IT2a | .21 | .24 | .30 | .27 | .25 |

The profile rises to the middle and stays high. It shows no sharp spot two-thirds along.

## Gate

Committed before any position after the opener was read.

| Case | supported | explained-by-control | refuted | undecided | Bar | Result |
|---|---|---|---|---|---|---|
| flat null | 0 | 0 | 168 | 32 | supported <= 10 | pass |
| position null | 0 | 0 | 172 | 28 | supported <= 10 | pass |
| p/f pairing | 188 | 4 | 0 | 8 | supported >= 160 | pass |
| p/f and t pairing | 0 | 190 | 0 | 10 | explained-by-control >= 160 | pass |

## Limits

* The planted pairing was about O/E 1.23. The pilot's 1.14 plant mostly read undecided, and the
  observed excess is that size.
* The synthetic books draw the two transcriptions independently. Neither alone passed the first part
  in any of the 200 books of either null.
* Paragraph starts are the editors' `<%>` marks.
* The outside figure, about twice a raw rate, was not recomputed. It does not hold each line's count.

## Files

| File | Content |
|---|---|
| `margins.csv`, `gate.csv`, `checks.csv` | gate stage |
| `results.csv`, `verdict.txt` | p or f and t |
| `beside_k.csv`, `beside_commas_joined.csv`, `beside_gaps.csv`, `profile.csv` | beside |

    t890_run.py IVTFF_DIR results/t890 gate
    t890_run.py IVTFF_DIR results/t890 score

Both stages rerun byte-identical with and without `-I`. The expected counts match a direct
enumeration of placements on lines of up to 12 slots.
