# T1819: reach the higher alignment table

**control-failed.** A clean planted copy of the Antidotarium is found at p <= .01 in 12/20 sections, against a bar of
18/20. The Circa instans is found in 20/20. The rule needs both books, so the run stopped: no forecast arm was run
and no `results/t1819_forecast.md` was written. No manuscript paragraph was aligned to a book.

## Deciding values

| value | Antidotarium | Circa instans | bar | verdict |
|---|---:|---:|---|---|
| clean plant found at p <= .01 | 12/20 | 20/20 | >= 18 | fails for the Antidotarium |

Fillers, abridged plants and the drifting habit: not run, by the stop rule.

## Against T1813

| clean plants | Antidotarium T1813 | T1819 | Circa T1813 | T1819 |
|---|---:|---:|---:|---:|
| found at p <= .01 | 5/20 | 12/20 | 20/20 | 20/20 |
| found at p <= .05 | 10/20 | 15/20 | 20/20 | 20/20 |
| score reaches the true-pairs table's | 4/20 | 20/20 | 12/20 | 20/20 |
| entries in their own paragraph | 58% | 85% | 85% | 92% |

The true-pairs table places 95% of the Antidotarium's entries and 95% of the Circa instans's
(`results/t1805/diag_clean.csv`).

![each clean plant against the true-pairs table](clean.svg)

## The eight misses (post hoc)

All are Antidotarium plants. Each scores above its true-pairs table.

| seed | p | score minus T1813's | score minus true table's | found by T1813 |
|---:|---:|---:|---:|---|
| 101 | .0606 | +0.00 | +3.09 | yes |
| 105 | .1091 | +15.90 | +5.67 | no |
| 106 | .0500 | +10.18 | +2.46 | no |
| 107 | .0200 | +26.06 | +1.30 | no |
| 114 | .0400 | +2.44 | +2.97 | no |
| 115 | .0938 | +7.41 | +1.38 | no |
| 116 | .0625 | +0.00 | +5.67 | yes |
| 118 | .0811 | +2.18 | +3.60 | no |

- The hypothesis holds in its first half only. The new search reaches the higher table in every plant, but that does
  not find the Antidotarium often enough.
- In these eight the search is not short of the true table. Block-permuted books, searched as hard, reach the true
  book's score too often.
- Seeds 101 and 116 score exactly as under T1813, which found both. Under this search their nulls reach that score,
  so T1813's two passes there came from nulls that were searched less hard.

## Where the reach comes from (post hoc)

| clean plants, of 40 | count |
|---|---:|
| reach the true-pairs table's score after the shifted diagonals alone | 40 |
| raised further by T1813's 64 starts | 0 |
| raised further by the block shifts | 25 |

The diagonals contain the true pairs of a clean copy by enumeration, as the plan says. So 40/40 does not show that the
search can climb to the true table from a wrong start. A copy with lost entries or length noise has no such diagonal.

## Checks

- Every one of the 40 scores is at least T1813's, as the plan requires.
- A full repeat with `PYTHONHASHSEED=1` (the first pass used 0) gave byte-identical `clean_trials.csv` and
  `clean_summary.csv`. `compare.csv` and `clean.svg`, rebuilt from the same files, were also identical.

## Commands

| command (from the repository root) | exit |
|---|---:|
| `sh scripts/t1819_run.sh clean ~/Source/voynich-research <scratch>/t1819_clean.log` | python 0 |
| `sh scripts/t1819_run.sh clean ~/Source/voynich-research <scratch>/t1819_rerun.log 1 <scratch>/t1819_rerun` | python 0 |
| `cmp <scratch>/t1819_rerun/clean_trials.csv results/t1819/clean_trials.csv` | 0 |
| `cmp <scratch>/t1819_rerun/clean_summary.csv results/t1819/clean_summary.csv` | 0 |
| `python3.14 -B -s scripts/t1819_check.py results/t1819/clean_trials.csv` | 0 |
| `python3.14 -B -s scripts/t1819_compare.py` | 0 |
| `python3.14 -B -s scripts/t1819_graph.py` | 0 |

At most 2 worker processes at nice 10.

## Changes after the plan

The first pass was stopped after 4 trials to free its slot, and resumed. The driver was then changed to keep written
trials and skip them (`831a8113`). The search, plants, seeds, nulls and bars are the committed ones. The repeat ran
all 40 from the start and matches, the first 4 included.

## Limits

- The Circa instans result has no false-positive check under this search: the fillers and drift arms were not run.
- A clean copy is one unbroken run of the whole book, the shape the diagonal starts have.
- The Antidotarium has 138 recipes against 292 paragraphs. T1805's score setting was kept and not retuned.
