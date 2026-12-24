# T1773: is a word's first i dotted by whether the previous word ended in a minim letter?

Issue #1379, T1771 rerun with a planted .6 and seed 1773. Plan: [plan.md](plan.md), pushed before
any T1773 value.

**Verdict under the plan's rule: supported.** Across the space, p = .0088 is below .01.

**The issue's gloss does not hold.** It reads supported as "43% or more of the inside strength".
The observed log odds ratio is .34, 24% of the inside 1.41. Its 95% interval, .08 to .59, stops
short of .6. There is a link across the space, and it is weaker than the planted one.

**Most of it follows abbreviated words.** After a word written in full the log odds ratio is .13
(p .41). After an abbreviated word it is .87 (post hoc). So this run does not show that the dotting
habit crosses a space between whole words.

## Deciding values

| check | value | bar | pass |
|---|---|---|---|
| positive control, inside the word | p = .0001 (log odds ratio 1.41, 0 of 10,000 at or above) | p below .001 | yes |
| size check, no effect | 11 of 1,000 below .01 | at most 20 | yes |
| power forecast, planted .6 | 984 of 1,000 below .01 | at least 970 | yes |
| **across the space** | **p = .0088 (log odds ratio .34, 87 of 10,000 at or above)** | **below .01 supported, above .05 refuted** | **supported** |
| corpus checksum | all files OK | pass | yes |
| counts and loader tallies | identical to T1771's | byte-identical | yes |
| two runs | 11 of 11 files identical | byte-identical | yes |

The sign is positive: more dotting after a minim letter, as the hypothesis had it.

The score used 6,088 first-letter units. 4,526 of them sit in the 61 strata that can move.

## Other readings, none deciding

![Log odds ratios with 95% intervals](odds.svg)

| reading | planned | units in strata that move | log odds ratio | 95% interval | p |
|---|---|---|---|---|---|
| inside the word | yes | 644 | 1.41 | .93 to 1.90 | .0001 |
| inside, final letters left out | yes | 618 | 1.49 | | .0001 |
| across the space | yes | 4,526 | .34 | .08 to .59 | .0088 |
| after a word written in full | yes | 3,207 | .13 | -.18 to .43 | .41 |
| after an abbreviated word | post hoc | 1,087 | .87 | .36 to 1.39 | .0004 |
| previous letter `t` left out | post hoc | 3,920 | .26 | .001 to .52 | .049 |
| across the space, 200,000 draws | post hoc | 4,526 | .34 | .08 to .59 | .0074 |

The intervals are Robins-Breslow-Greenland, added after the score was seen.

### Previous letter in full

Dotted count against the stratum's share, for the minim letters and the two clearest others. All
letters are in `letters.tsv`.

| previous letter | minim | units | dotted minus expected, points | p against the rest |
|---|---|---|---|---|
| `n` | yes | 874 | +1.4 | .089 |
| `m` | yes | 190 | +3.5 | .074 |
| `u` | yes | 97 | +1.6 | .37 |
| `t` | no | 602 | -3.8 | .0007 |
| `b` | no | 136 | -5.3 | .014 |

No minim letter stands out alone. The clearest departure is less dotting after `t`. That is one of
16 groups, and the table was not corrected for that.

### Per writer

| writer | units in strata that move | log odds ratio | p |
|---|---|---|---|
| 1 | 1,200 | .51 | .014 |
| 2 | 174 | .36 | .76 |
| 6 | 86 | .20 | .94 |
| 7 | 963 | .24 | .44 |
| 8 | 233 | -.86 | .14 |
| 9 | 1,870 | .42 | .041 |

Writers 10 to 13 have no stratum that can move.

## What to keep in mind

* **The p is close to the bar.** .0088 is about 1.3 Monte Carlo standard errors under .01. With
  200,000 draws it is .0074, so the draw count does not decide the verdict.
* **The abbreviation split is unexplained.** This run does not say why the link sits there. The
  split after full words was planned; the one after abbreviated words was not.
* **The positive control is not new evidence.** It is T1771's on the same data. It compares positions
  within a word and rests on 644 units.
* **The power gate was close to known.** T1771 had shown 980 of 1,000 at .60.

## What the plan got wrong

Nothing that changes a value. It flagged beforehand that p below .01 cannot show the 43% the issue
names, and both readings are given above. The post hoc rows and the intervals were not in it.

`scripts/data_graphs.py` differs from the graph skill's current copy in `legend` and in two added
heatmap helpers. It was imported as it is, since this task writes only its own files.

## Commands

Run from `scripts/` with `nice -n 10 python3.14 -I -B`, one process at a time.

| command | exit |
|---|---|
| `shasum -a 256 -c SHA256SUMS` (in the corpus folder) | 0 |
| `t1773_selftest.py` | 0 |
| `t1773_run.py counts` | 0 |
| `t1773_run.py reference` | 0 |
| `t1773_run.py gates` | 0 |
| `t1773_run.py score` | 0 |
| `t1773_run.py beside` | 0 |
| `t1773_posthoc.py` | 0 |
| `t1773_plot.py` | 0 |
| `t1773_repeat.sh <scratch>` | 0 |

`-I` gives each run a random hash seed.

## Data

Mayr et al., Nuremberg Letterbooks, Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z;
Zenodo record 13881575, CC-BY 4.0. No corpus text is committed.
