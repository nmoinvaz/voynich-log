# T1763 plan: do letter forms adapt across the word space?

Issue #1369. Written before any association between a form and a neighbor letter was computed.
Only loader tallies and form margins had been seen (`loader.tsv`, `counts.tsv`).

## Data

Nuremberg Letterbooks, books 2 to 5 (1408 to 1423), Zenodo 13881575 v1, CC-BY 4.0. Cite Mayr et al.,
Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z. Copy at
`~/Source/voynich-log/dl/t1762_nuremberg`; `shasum -a 256 -c SHA256SUMS` passed.

## What the corpus turned out to hold

The `diplomatic-regularised` files carry two transcriptions. Line `TextEquiv`s are diplomatic.
The `div/TextEquiv` of each file is regularised: it has no `ſ`, `ʒ`, `ı` or `ȷ`. The letter counts
in the runner message add the two together. Only the line transcription is used.

* Plain `z` never occurs in the diplomatic lines. The z/ʒ pair has one form and adds nothing.
* Under the rule's lowercasing, 3,941 of 3,973 word-initial round `s` are capital `S`, and 12,218
  of 12,273 word-initial dotted `j` are capital `J`. Those two contrasts are capitalization more
  than letter form. The rule is kept as written. The reading without capitals is reported beside it.

## Loader (`scripts/t1763_load.py`)

* Pages: the `basic` files of `Band2` to `Band5`, sorted by file name; one page per `imageFilename`.
* Lines: diplomatic `TextLine`s with that `imageFilename`, in the basic file's line order. Lines
  missing from the basic file go at the end of the page.
* A line id found in two letter files is dropped, both times (6 ids).
* Only lines with a single `writerID`.
* Text: line `TextEquiv/Unicode`, with `<ex>` removed, NFC. `<add>` and `<hi>` content is kept.
  `<del>`, `<gap>` and `<note>` leave a mark. A token holding a mark is not a word: it gives no
  units and no word pairs with its neighbor across it.
* A token is a whitespace-separated string. A word is a token with at least one letter. Its
  letters are its Unicode letters with their combining marks; other characters are dropped. A token
  with no letter (`/`, `.`, `~`, `=`) is skipped, so "previous word" looks past it.
* Unit: a letter whose lowercased base code point is one of `i ı z ʒ j ȷ s ſ`. A capital counts as
  its lowercase form.
* Edges: `initial` is a word's first letter, neighbor the previous word's last letter on the line.
  `final` is its last letter, neighbor the next word's first letter. A one-letter word gives both.
  `internal` is any letter that is neither first nor last, neighbor the letter before it.
* Neighbor: the NFD base letter, lowercased.

## Statistic

Strata: letter pair x edge x writer x book. In each stratum, neighbor letters with fewer than 50
units are pooled as `other`.

Generalized Cochran-Mantel-Haenszel chi-square (general association), the form being the rows. The
rows are the eight forms, so no dotted-for-long coding is needed: each stratum has two of them,
and the statistic is the sum over letter pairs of `d' V^- d`, where `d` sums observed minus expected
marked-form counts by neighbor letter and `V` sums the hypergeometric covariances. Zero pivots are
skipped.

## Null

10,000 permutations of form within page x letter pair x edge cells, `random.Random(1763)`, one-sided
upper, p = (1 + number at or above) / 10,001. Cells are as the rule says, not split by writer, so
a page with two writers can move forms between their strata. Stratum margins and `V` are recomputed
for every permutation.

## Order and gates

1. **Positive reference.** Internal units, same statistic and null (cells page x letter pair).
   It must give p below .001. Otherwise the verdict is control-failed and nothing else is scored.
2. **Size check.** 1,000 copies with no effect. At most 20 may give p below .01.
3. **Power forecast.** 1,000 copies with the planted effect. At least 970 must give p below .01.
4. **Score** the across-space units, only if 1 to 3 pass.

A failed size check or forecast gives control-failed. For a failed forecast the shift is raised
through .4, .5, .6, .8, 1.0 until 970 copies pass, and that shift is reported.

### Copies

Each across-space unit in page x letter pair x edge cell `c` is redrawn as marked with probability
`logistic(logit(n1c / Nc) + shift)`, where `n1c / Nc` is the cell's marked share. Only the margins
are used, so the observed association is erased. All-one-form cells stay as they are.

For the forecast, half of the distinct neighbor letters (rounded down) are drawn anew for each
copy. For units after or before one of them, the log odds of the commoner form of that letter pair
and edge rise by .3. For the size check the shift is zero.

Copy `k` uses `random.Random('1763 copy <shift> <k>')`. Each copy is tested with 1,000 permutations.
Permutation `b` uses `random.Random('1763 perm <b>')` and is shared by all copies, so a copy's
permutation is the first `n1c` of the shuffled cell. p = (1 + number at or above) / 1,001.

A copy's permutations stop once its p can no longer fall below .01. Where the recomputed `V` is
close to the `V` at expected margins, a first-order correction stands in for a full solve. A full
solve is done whenever the approximate value is within 2% + 0.5 of the copy's statistic. The script
checks the largest error on 2,000 draws and stops if it passes half that margin.

## Decision

On the across-space p from step 4:

| p | verdict |
|---|---|
| below .01 | supported: letter forms adapt across the space |
| above .05 | refuted |
| otherwise | mixed |

Undecided if two full runs are not byte-identical or the checksum fails.

## Not deciding

Reported beside the verdict, none of them able to change it:

* each letter pair and edge, and each writer;
* Cramer's V of form by neighbor letter for each letter pair, across the space and inside the word;
* capitals left out as units;
* pairs with punctuation between the words left out;
* the word held: forms permuted within word (its pair letters neutralized) x edge x writer x book;
* the two-row coding (marked against plain) in place of the eight forms.

## Determinism

No set is iterated unsorted. The two runs use `PYTHONHASHSEED` 0 and 1, `python3.14 -B -s`,
`nice -n 10`, at most 2 processes.
