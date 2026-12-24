# T1763: do an ordinary scribe's letter forms adapt across the word space?

Issue #1369. Plan: [plan.md](plan.md), pushed before any value it judges.

**Verdict: control-failed.** The power forecast falls short: 822 of 1,000 planted copies reach p
below .01, against 970 needed. The across-space statistic was never computed, and none of the
non-deciding across-space readings either. The question stays open.

## Deciding values

| check | value | bar | pass |
|---|---|---|---|
| positive reference, inside the word | p = .0001 (chi-square 12,866.4, 44 df, 0 of 10,000 at or above) | p below .001 | yes |
| size check, no effect | 13 of 1,000 below .01 | at most 20 | yes |
| power forecast, shift .3 | 822 of 1,000 below .01 | at least 970 | **no** |
| corpus checksum | all files OK | pass | yes |
| two runs | 14 of 14 files identical | byte-identical | yes |
| across the space | not computed | p below .01 or above .05 | not run |

The shift that gives 97%, on the plan's grid:

| shift (log odds) | copies below .01 | of |
|---|---|---|
| 0 | 13 | 1,000 |
| .3 | 822 | 1,000 |
| .4 | 992 | 1,000 |

The bar is crossed between .3 and .4. The grid does not place it more finely.

![Copies below .01 against the planted shift](power.svg)

## Units

267,222 units from 48,076 lines on 1,668 pages: 98,183 across the space and 169,039 inside words.
Per stratum counts are in `counts.tsv`, loader tallies in `loader.tsv`.

| across the space | plain form | marked form |
|---|---|---|
| initial i / ı | 3,606 | 2,778 |
| initial z / ʒ | 0 | 5,728 |
| initial j / ȷ | 12,273 | 22 |
| initial s / ſ | 3,973 | 21,181 |
| final i / ı | 265 | 257 |
| final z / ʒ | 0 | 10,257 |
| final j / ȷ | 846 | 366 |
| final s / ſ | 30,843 | 5,788 |

## What the issue and the runner message had wrong

These bear on any new rule. The across-space value is still unseen, so one can be fixed cleanly.

* **The letter counts mix two transcriptions.** Line `TextEquiv`s are diplomatic. Each file's
  `div/TextEquiv` is a regularised text with no `ſ`, `ʒ`, `ı` or `ȷ`. The message's counts add the
  two.
* **There is no z/ʒ choice.** Plain `z` never occurs in the diplomatic lines, so the pair adds
  nothing. Its 15,985 across-space units are all `ʒ`.
* **Lowercasing turns capitals into letter forms.** The rule lowercases the text. So 3,941 of the
  3,973 word-initial round `s` are capital `S`, and 12,218 of the 12,273 word-initial dotted `j`
  are capital `J`. A result on those two contrasts would have reflected which words are
  capitalized. A new rule should leave capitals out as units.

The plan stated all three before any value was computed. It kept the rule on capitals, with a
reading without them beside it. That reading was not run either.

## Limits of the forecast

The 822 holds for the plan's reading of the planted effect: forms redrawn from each cell's marked
share, and the half of the neighbor letters drawn over every distinct letter, rare ones included.
It is not a bound on what another design could detect.

## Commands

Run from `scripts/` with `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s`, at most 2 processes.

| command | exit |
|---|---|
| `shasum -a 256 -c SHA256SUMS` (in the corpus folder) | 0 |
| `t1763_counts.py` | 0 |
| `t1763_selftest.py` | 0 |
| `t1763_test.py reference` | 0 |
| `t1763_sim.py check` | 0 |
| `t1763_sims.sh` | 3 (the forecast gate fails) |
| `t1763_shift.sh` | 0 |
| `t1763_plot.py` | 0 |
| `t1763_repeat.sh <scratch>` | 0 |
| `t1763_test.py score`, `t1763_test.py beside` | not run |

The second run used `PYTHONHASHSEED=1`: all 14 output files it wrote are byte-identical to the first run's.

The simulation replaces most full solves with a first-order correction. Its largest error over
2,000 draws was .19 of the margin that triggers a full solve (`approximation.txt`; the limit was
.5).

## Data

Mayr et al., Nuremberg Letterbooks, Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z;
Zenodo record 13881575, CC-BY 4.0. No corpus text is committed.
