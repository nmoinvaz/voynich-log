# T1813: a harder search for the pharmacopoeia alignment

**control-failed.** A clean planted copy of the Antidotarium is found at p <= .01 in 5/20 sections, against a bar of
18/20. The Circa instans is found in 20/20. The rule needs both books, so the run stopped: no forecast arm was run
and no `results/t1813_forecast.md` was written. No manuscript paragraph was aligned to a book.

## Deciding values

| value | Antidotarium | Circa instans | bar | verdict |
|---|---:|---:|---|---|
| clean plant found at p <= .01 | 5/20 | 20/20 | >= 18 | fails for the Antidotarium |

Fillers, abridged plants and the drifting habit: not run, by the stop rule.

## Against T1805

| clean plants | Antidotarium T1805 | T1813 | Circa T1805 | T1813 |
|---|---:|---:|---:|---:|
| found at p <= .01 | 4/20 | 5/20 | 10/20 | 20/20 |
| found at p <= .05 | 6/20 | 10/20 | 12/20 | 20/20 |
| entries in their own paragraph | 24% | 58% | 37% | 85% |

Post hoc, against the table counted from the true pairs (`compare.csv`; `results/t1805/diag_clean.csv`):

| clean plants | Antidotarium | Circa instans |
|---|---:|---:|
| search reaches the true-pairs table's score | 4/20 | 12/20 |
| not found and below that score | 13 | 0 |
| not found although at or above it | 2 | 0 |

For the Antidotarium the search still misses in most of the failed plants. In two it scores as high as the true table
and the null still matches it.

![clean plants under the harder search](clean.svg)

## Checks

- Every one of the 40 scores is at least T1805's, as the plan requires.
- A repeat with `PYTHONHASHSEED=1` (the first run used 0) gave byte-identical `clean_trials.csv` and
  `clean_summary.csv`. `compare.csv` and `clean.svg`, rebuilt from them, were also identical.

## Commands

| command (from the repository root) | exit |
|---|---:|
| `sh scripts/t1813_run.sh clean ~/Source/voynich-research <scratch>/t1813_clean.log` | python 0 |
| `PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1813_search.py clean ~/Source/voynich-research <scratch>/t1813_rerun` | not captured; all 40 trials and both files written |
| `python3.14 -B -s scripts/t1813_check.py` | 0 |
| `python3.14 -B -s scripts/t1813_graph.py` | 0 |

At most 2 worker processes at nice 10.

## Limits

- The Circa instans result has no false-positive check under this search: the fillers and drift arms were not run.
- A clean copy is one unbroken run of the whole book. The diagonal starts have that shape, so abridged copies would
  likely be harder.
- The Antidotarium has 138 recipes against 292 paragraphs. T1805's score setting was kept and not retuned.
- The run does not separate what the diagonal starts, the random starts and the extra rounds each contribute.
