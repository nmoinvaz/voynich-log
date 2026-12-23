# T1520: independent recount of T122 (F119)

**Verdict: supported.** F119's pair counts reproduce exactly and its kept shares are within
tolerance. The call follows: kept stays far below the 20% line, so adjusted line ends do not
explain the reset.

## Deciding rows

| name | T122 | recount | tolerance | pass |
|---|---:|---:|---:|---|
| across pairs, all lines | 2,385 | 2,385 | exact | yes |
| across pairs, adjusted ends removed | 1,681 | 1,681 | exact | yes |
| kept, all lines, T122's seeds | 6% | 6.41% | printed digit | yes |
| kept, adjusted ends removed, T122's seeds | 3% | 3.30% | printed digit | yes |
| kept, all lines, own draws | 6% | 8.01% | 3.80 pp | yes |
| kept, adjusted ends removed, own draws | 3% | 1.98% | 4.63 pp | yes |
| call: kept after removal <= 20% | yes | yes | exact | yes |

The committed loader, which keeps braced letters, gives the F119 note's values: 2,384 and 1,687
pairs, 7.31% and 1.62% kept. The line count, 2,467, matches T113's table. All rows are in
`checks.csv`.

## Draw noise

T122 used 5 shuffles per excess and one sample of within-line pairs. Over 200 sampling seeds, its
statistic ranges from 5.54% to 7.65% on all lines and from 3.06% to 4.39% after removal. With 200
shuffles the two shares are 8.01% and 1.98%. No value approaches 20%.

The tolerance formula in `plan.md` leaves out the spread from the within-line sample (0.50 and
0.15 pp). Adding it would only widen the tolerances.

## Unstated steps

The report and task row do not state these. Each row switches one step to the plan's first choice
and keeps the rest as T122 had them. Logged loader; the reviewed convention gives 2,385 and 1,681
pairs, 6.41% and 3.30%.

| step | T122's code | other choice | pairs | pairs cut | kept | kept cut |
|---|---|---|---:|---:|---:|---:|
| pages kept | `f<number>` pages only, so fRos is out | every $L=B page | 2,395 | 1,689 | 6.75% | 0.51% |
| words with a non-letter | dropped whole | delete the non-letters | 2,385 | 1,676 | 7.78% | 1.36% |
| `<~>` marker | removed, joining words | word break | 2,385 | 1,681 | 6.82% | 3.76% |
| symbol at a word edge | glyph (`ch`, `sh`, `cth`, ... are one) | EVA character | 2,385 | 1,681 | 7.64% | 3.31% |
| 1-2 glyph word | counted in glyphs | counted in characters | 2,385 | 1,695 | 6.41% | 0.45% |
| shuffles per excess | 5, seeds 0-4 | 200, seed 1 | 2,385 | 1,681 | 7.85% | 1.63% |
| within-line baseline | sample the size of the across set, seed 1 | all within pairs | 2,385 | 1,681 | 6.40% | 3.61% |
| removing a line | drop the pair below it | delete it and re-pair | 2,385 | 1,670 | 6.41% | 3.15% |
| removing a line | drop the pair below it | drop both its pairs | 2,385 | 1,202 | 6.41% | 4.98% |

The call holds in every row. Coupling (mutual information between the last symbol of a word and
the first of the next, less its shuffle mean) and kept (across excess over within excess) match
the plan's first choice.

The logged loader deletes `{...}` with its letters. The issue names this one.

## Blind counts

`blind.txt` was committed before T122's code was read. It gave 2,395 and 1,698 pairs, 9.70% and
2.83% kept. The pair gap comes from the steps above, mainly the fRos pages.

## Independence

Before the blind counts were pushed, only these were read: the two reports, the two task rows,
F113, F119, the issue, the head of the ZL file, and the top docstring of `t117_122.py` and of
`t113_116.py`.

T122 imports `mx.py` and `vx.py`, which this runner had read in earlier tasks. Nothing of their
content was used for the blind counts, which missed on the loader steps.

## Commands

All from the worktree root, with `nice -n 10`.

| command | exit |
|---|---:|
| `python3.14 -I -B scripts/t1520_count.py ~/Source/voynich-log/dl > results/t1520/blind.txt` | 0 |
| `python3.14 -I -B scripts/t1520_recount.py ~/Source/voynich-log/dl results/t1520 > results/t1520/recount.txt` | 0 |

A second run of each was compared with `cmp`: `blind.txt`, `recount.txt`, `checks.csv` and
`unstated.csv` are byte-identical. `-I` leaves the hash seed random, and no value depends on set
order.

The run was on the Mac with Python 3.14, not on surface-laptop-4 with 3.10 as the issue says.

## Text notes on T122's files

- `tasks.csv:123` says "after removing lines". `scripts/t117_122.py:96` drops only the pair below
  an adjusted line and keeps the pair above it.
- `findings.csv:120`: the notes cell starts with a stray "; ".
- `scripts/vx.py` reads `voynich_20261028/data/ZL3b-n.txt` under its REPO argument, which this
  repository does not hold. The copy in the original research tree equals `dl/ivtff/ZL3b-n.txt`.
