# T1766: do an ordinary scribe's letter forms adapt across the word space, letter pairs fixed?

Issue #1372. Plan: [plan.md](plan.md), pushed before any value it judges.

**Verdict: supported** under the fixed rule: across the space, form goes with the neighbor letter at
p = .0001.

**Do not read this as scribes picking a letter form by the next word.** A post hoc check shows 92% of
the word-final long `ſ` sit in words the editor expanded. They are last only because the expansion
was removed. Without those words the association is far weaker, and with the word also held it is
not significant (p = .085).

## Deciding values

| check | value | bar | pass |
|---|---|---|---|
| positive reference, inside the word | p = .0001 (chi-square 12,320.3, 41 df, 0 of 10,000 at or above) | p below .001 | yes |
| size check, no effect | 11 of 1,000 below .01 | at most 20 | yes |
| power forecast, shift .5 | 1,000 of 1,000 below .01 | at least 970 | yes |
| **across the space** | **p = .0001** (chi-square 3,012.4, 34 df, 0 of 10,000 at or above) | below .01 supported, above .05 refuted | **supported** |
| corpus checksum | all files OK | pass | yes |
| two runs | 18 of 18 files identical | byte-identical | yes |

## What the plan got wrong

### Abbreviated words

The issue and the plan took a last-letter `ſ` to be a choice of form at a word's end. The loader
removes the editor's `<ex>` expansion, so an abbreviated word ends where the scribe stopped writing.
Its `ſ` is a letter from inside the word.

| unit | units | in an expanded word |
|---|---|---|
| final long `ſ` | 5,788 | 5,302 (91.6%) |
| final round `s` | 30,826 | 2,134 (6.9%) |
| final dotless `ı` | 257 | 232 (90.3%) |
| final dotted `i` | 265 | 66 (24.9%) |
| initial `i` and `ı` | 6,371 | 280 (4.4%) |

Both readings, the second post hoc:

| across the space | all words (scored) | no expanded words |
|---|---|---|
| both letter pairs | 3,012.4 on 34 df, p .0001 | 441.3 on 33 df, p .0001 |
| initial i / ı | 229.5 on 10 df, p .0001 | 216.3 on 10 df, p .0001 |
| final s / ſ | 2,782.9 on 24 df, p .0001 | 225.0 on 23 df, p .0001 |

The verdict is the same under both. The size of the final-`s` result is not.

![Share of word-final long s by the next word's first letter](final_s.svg)

### The word held

The plan named the word-held reading as what separates a letter adapting from word choice. Its word
key is the written word, so an abbreviated word and a full word with the same letters share a key.
Without expanded words (post hoc):

| word held, no expanded words | p | units that can move, of all |
|---|---|---|
| both letter pairs | .085 | not counted |
| initial i / ı | .115 | 5,276 of 6,091 |
| final s / ſ | .182 | 1,563 of 29,178 |

A unit can move only if its word takes both forms in that writer and book. So the final-`s` test
rests on few units and says little. The initial-`i` test keeps most of its units. No power was
forecast for any of these, so they are not evidence that no link exists.

### Final i / ı adds nothing

Its 522 units fall into writer x book strata where no neighbor letter reaches 50. All pool as
`other`, giving 0 df. The deciding statistic rests on initial i / ı and final s / ſ.

## Not deciding

| letter pair and edge | units | chi-square | df | p | Cramer's V |
|---|---|---|---|---|---|
| initial i / ı | 6,371 | 229.5 | 10 | .0001 | .29 |
| final i / ı | 522 | 0 | 0 | 1 | .37 |
| final s / ſ | 36,614 | 2,782.9 | 24 | .0001 | .29 |
| inside i / ı | 98,472 | 12,243.8 | 22 | .0001 | .35 |
| inside s / ſ | 54,075 | 76.5 | 19 | .0070 | .04 |

Inside a word `s` is nearly always long (88 round of 54,075), so its inside-word value is small.

| writer | units across | p |
|---|---|---|
| 1 | 11,357 | .0001 |
| 2 | 1,420 | .27 |
| 6 | 1,254 | .025 |
| 7 | 7,888 | .0001 |
| 8 | 1,724 | .019 |
| 9 | 19,615 | .0001 |
| 10 to 13 | 249 | no df |

* No punctuation between the words: p .0001 (41,930 units).
* Word held, all words: p .0001. See the flaw above.

F062's measure on these lines, the Spearman correlation between letter pairs' preference across the
space and inside words:

| text | cells | rho |
|---|---|---|
| Nuremberg, all letter pairs | 494 | +.10 |
| Nuremberg, cells of the two letter pairs | 85 | -.04 |
| five languages (F062) | 119 to 225 | -.18 to +.09 |
| Voynich A and B (F062) | 73 and 72 | +.46 and +.62 |

The Nuremberg lines sit at the language end. F062 cut its languages into 8-word lines and ranked ties
by order; this run uses the written lines and average ranks, so the comparison is approximate.

## Units

196,054 units from 48,076 lines on 1,668 pages: 43,507 across the space and 152,547 inside words.
Per stratum counts are in `counts.tsv`, loader tallies in `loader.tsv`. 30 capitals at a unit's
position were left out. No precomposed accented letter occurred.

## Commands

Run from `scripts/` with `nice -n 10 python3.14 -B -s`, `PYTHONHASHSEED=0`, at most 2 processes.

| command | exit |
|---|---|
| `shasum -a 256 -c SHA256SUMS` (in the corpus folder) | 0 |
| `t1766_selftest.py` | 1, then 0 |
| `t1766_counts.py` | 0 |
| `t1766_test.py reference` | 0 |
| `t1766_sim.py check` | 0 |
| `t1766_sims.sh` | 0 |
| `t1766_test.py score` | 0 |
| `t1766_test.py beside` | 0 |
| `t1766_posthoc.py` | 0 |
| `t1766_plot.py` | 0 |
| `t1766_repeat.sh <scratch>` | 126, then 0 |

* The self-test first failed because its expected list had two units in the wrong order. The test was
  corrected, not the loader, before any judged value.
* The repeat script first lacked its execute bit and ran nothing.
* The second run used `PYTHONHASHSEED=1`. All 18 files it wrote are byte-identical to the first
  run's. The word-held post hoc rows and `held_cells.tsv` were added afterwards; `t1766_posthoc.py`
  was run again both ways and its three files are identical.
* No value depends on set order.

The simulation's first-order correction had a largest error of .0027 of its margin over 2,000 draws
(`approximation.txt`; limit .5).

## Data

Mayr et al., Nuremberg Letterbooks, Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z;
Zenodo record 13881575, CC-BY 4.0. No corpus text is committed.
