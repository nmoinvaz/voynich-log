# T1766 plan: do letter forms adapt across the word space, with the letter pairs fixed?

Issue #1372. A new test, not a recount of T1763. Written before any association between a form and
a neighbor letter of these two letter pairs was computed. From T1763 its author had seen the form
margins per letter pair and edge, and the within-word statistic over four letter pairs together.
The across-space statistic has never been computed.

## Data

Nuremberg Letterbooks, books 2 to 5 (1408 to 1423), Zenodo 13881575 v1, CC-BY 4.0. Cite Mayr et al.,
Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z. Copy at
`~/Source/voynich-log/dl/t1762_nuremberg`; `shasum -a 256 -c SHA256SUMS` passed. Text comes from
line (`TextLine`) `TextEquiv`s only. The regularised `div/TextEquiv` is never read. No script calls
the solver (solver commit 73d38a1c).

## Loader (`scripts/t1766_load.py`, on top of `t1763_load.py`)

Pages, lines, writers, words, edges and neighbors are T1763's, imported unchanged:

* one page per `imageFilename` of the `basic` files; lines with a single `writerID`; a line id found
  in two letter files is dropped;
* `<ex>` removed, NFC; a token holding `<del>`, `<gap>` or `<note>` is not a word and no pair
  crosses it; a token with no letter is skipped;
* neighbor: previous word's last letter for a first letter, next word's first letter for a last
  letter, same line; inside the word, the letter before. It is the NFD base letter, lowercased.

What changes is which letters are units:

| letter pair | plain | marked | across the space | inside the word |
|---|---|---|---|---|
| dotted or dotless i | `i` | `ı` | first letter, last letter | any other letter |
| round or long s | `s` | `ſ` | last letter only | any letter but the first and last |

* **Case kept.** A unit's code point is exactly one of `i ı s ſ`. `I`, `S` and `İ` are not units.
* A word-initial `s` or `ſ` is not a unit.
* A one-letter word `i` or `ı` is both a first and a last letter and gives both units. A one-letter
  `s` or `ſ` gives the last-letter unit only.
* The form is read from the letter's first code point. Combining marks are ignored. A precomposed
  accented letter (`í`, `ĩ`) is not a unit, as in T1763. Both are tallied in `loader.tsv`.

## Statistic

As T1763 (`t1763_stats.py`, unchanged). Strata: letter pair x edge x writer x book. In each stratum,
neighbor letters with fewer than 50 units are pooled as `other`. Generalized Cochran-Mantel-Haenszel
chi-square of form by neighbor letter, summed over the two letter pairs.

## Null

10,000 permutations of form within page x letter pair x edge cells, `random.Random(1766)`,
one-sided upper, p = (1 + number at or above) / 10,001.

## Order and gates

Each step is committed and pushed before the next.

1. **Counts** per stratum (`counts.tsv`), loader tallies (`loader.tsv`).
2. **Positive reference.** Units inside the word, same statistic and null. It must give p below .001.
3. **Size check.** 1,000 copies with no effect. At most 20 may give p below .01.
4. **Power forecast.** 1,000 copies with the planted effect. At least 970 must give p below .01.
5. **Score** the across-space units, only if 2 to 4 pass.

A failed step 2, 3 or 4 gives control-failed and the manuscript is not scored. For a failed forecast
the shift is raised through .6, .8, 1.0, 1.5, 2.0 until 970 copies pass, and that shift is reported.

### Copies

Only form margins and neighbor letters enter, never their pairing. Each across-space unit in cell
`c` is redrawn as marked with probability `logistic(logit(n1c / Nc) + shift)`, where `n1c / Nc` is
the cell's marked share. All-one-form cells stay as they are.

For the forecast, half of the distinct neighbor letters (rounded down) are drawn anew for each
copy. For units after or before one of them, the log odds of the commoner form of that letter pair
and edge rise by .5. For the size check the shift is zero.

Copy `k` uses `random.Random('1766 copy <shift> <k>')`. Each copy is tested with 1,000 permutations.
Permutation `b` uses `random.Random('1766 perm <b>')`, shared by all copies. p = (1 + number at or
above) / 1,001. A copy's permutations stop once its p can no longer fall below .01. T1763's
first-order correction stands in for a full solve far from the copy's statistic; its largest error
on 2,000 draws is checked first and the run stops if it passes half the margin.

## Decision

On the across-space p from step 5:

| p | verdict |
|---|---|
| below .01 | supported: letter forms adapt across the space |
| above .05 | refuted |
| otherwise | mixed |

Control-failed as above. Undecided if two full runs are not byte-identical or the checksum fails.

## Not deciding

Reported beside the verdict, none able to change it:

* each letter pair and edge, and each writer;
* Cramer's V of form by neighbor letter for each letter pair, across the space and inside the word;
* pairs with punctuation between the words left out;
* the word held: forms permuted within word (its pair letters neutralized) x edge x writer x book;
* F062's measure on these lines: over pairs of letters (x, y), the Spearman correlation between
  observed over expected across the space (x ends a word, y starts the next) and observed over
  expected inside words (x then y). Cells with at least 20 expected across-space pairs, as F062.
  A pair holding a capital is left out on both sides, ties take their average rank (F062 ranked
  them by order), and letters are read as neighbors are (NFD base). Two readings:
  all cells, which compares with F062's numbers; and only the cells of the two letter pairs
  (x is `i ı s ſ`, or y is `i ı`).

A supported result alone would not separate a glyph adapting from word choice: the next word depends
on this one. The word-held reading is what bears on that.

## Determinism

No set is iterated. The two runs use `PYTHONHASHSEED` 0 and 1, `python3.14 -B -s`, `nice -n 10`,
at most 2 processes.
