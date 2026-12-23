# T1107 · Independent recount of T625's star-section paragraph cycle test

**Supported.** A recount from T625's README, plan and F698, in standard-library Python, reproduces
every count exactly. The null means and p values agree within 3 Monte Carlo standard errors, once
one unstated parse step (what counts as a readable word) follows T625's code. Without that step the
ZL core null mean misses, and the plan is to blame.

The counts were written and hashed ([lock.txt](lock.txt)) before T625's scripts were read. They
did not change after reading.

## Result

Section S is the 25 pages with `$I=S`, in file order. T625's conventions are applied. The exact
null mean is computed without draws. The 200,000-draw columns use seed 11070. The 4,999-draw
columns use seed 1107, as published.

| Reading | Unit | Paragraphs | Pairs (pub.) | Across pages (pub.) | Matches (pub.) | Across (pub.) |
|---|---|---:|---:|---:|---:|---:|
| ZL | whole | 292 | 285 (285) | 160 (160) | 1 (1) | 0 (0) |
| ZL | core | 292 | 281 (281) | 158 (158) | 2 (2) | 1 (1) |
| IT2a | whole | 298 | 291 (291) | 162 (162) | 1 (1) | 0 (0) |
| IT2a | core | 298 | 287 (287) | 160 (160) | 3 (3) | 2 (2) |

| Reading | Unit | Exact null mean | Mean, 200k draws | Published mean | SD, 200k | Published SD | p, 200k | Published p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | whole | 1.1470 | 1.1468 | 1.174 | 0.975 | 0.988 | .7198 | .7256 |
| ZL | core | 2.6588 | 2.6566 | 2.694 | 1.512 | 1.513 | .7667 | .7762 |
| IT2a | whole | 1.0478 | 1.0470 | 1.040 | 0.924 | 0.928 | .6894 | .6908 |
| IT2a | core | 2.8381 | 2.8375 | 2.846 | 1.576 | 1.560 | .5521 | .5576 |

Every row is within 3 combined standard errors of the published value (`pass2_compare.tsv`).
The published means come from 4,999 draws, so they carry their own error of about .014 to .022.
The exact means differ from the published ones by .035 or less, which is 1.9 SE of the published draws at most.

Matched pairs, T625's reading (`pass2_matches.txt`):

| Reading | Unit | Pair | Page | Opening |
|---|---|---|---|---|
| ZL | whole | 224, 231 | f113v | polaiin |
| ZL | core | 21, 28 | f103r, f103v | a |
| ZL | core | 224, 231 | f113v | olaii |
| IT2a | whole | 232, 239 | f113v | polaiin |
| IT2a | core | 23, 30 | f103r, f103v | a |
| IT2a | core | 176, 183 | f111r, f111v | ola |
| IT2a | core | 232, 239 | f113v | olaii |

## Controls

All pass (`controls.csv`): a 15-paragraph toy with a hand count (8 pairs, 7 across pages, 4 matches,
3 across); the exact mean checked against full enumeration of 1,440 shuffles, with and without gaps;
a planted period-7 sequence in which all 53 pairs match; an all-distinct sequence with exact mean 0;
the exact mean against 20,000 shuffles of a synthetic sequence; and a planted cycle found at p .0005.

## Unstated-steps table

The plan names "T385's paragraph reader" and "T386 core", and says nothing of the parse steps below.
Each is a plan defect. The last column shows the effect of switching the step from my blind choice
to T625's, one at a time (`steps.tsv`). Counts and pair numbers never move.

| # | Step | My blind choice | T625's code | Effect on a number |
|---|---|---|---|---|
| U1 | comma in a word (ZL) | breaks the word | breaks (`t385_common.py:22`) | none; joining gives 283 core pairs, not 281, so the published 281 implies a split |
| U2 | `[a:b]` | takes a | takes a (`t385_common.py:21`) | none |
| U3 | word with `?` | skip to next word | skipped by the word filter (`t385_common.py:31`) | none |
| U4 | glyph units | cth ckh cph cfh ch sh, else one letter | the same (`song_check.py:22`) | none |
| U5 | `{...}` | one glyph, as written | braces dropped, inner text spliced (`t385_common.py:22`) | none |
| U6 | apostrophe, `@nnn;` code | removed or one glyph | the word is dropped by the `[a-z]+` filter (`t385_common.py:31`) | **ZL core exact mean 2.5921 → 2.6588** |
| U7 | `<->`, `<~>` | break | `<->` breaks; every other tag is deleted, so `<~>` joins (`t385_common.py:21-22`) | none |
| U8 | line without a readable word | kept in its paragraph | dropped; a `<%>` on it is lost (`t385_common.py:32`) | none |
| U9 | paragraph start | a `<%>` line | `<%>` or an `@` locus (`t385_common.py:30`) | none |
| U10 | gaps in the shuffle | shuffled with the items | the same (`t625_cycle.py:17-24`) | none |
| U11 | SD | sample SD | population SD (`t625_cycle.py:40`) | under .0002 |
| U12 | "first readable word" | a word without `?` | a word that fully matches `[a-z]+` | the same as U6 |

U6 is the one that matters. Three ZL paragraphs open with a word that has a rare-glyph code or an
apostrophe: `@199;aiin` (para 64), `pches@186;chy` (202) and `f{c'hh}dar` (258). T625 skips them
and takes the next word (`dar`, `ypcheedy`, `qopchol`), as `pass2_ZL_paragraphs.tsv` shows; I kept them.
The three cores change with them, and the ZL core null mean shifts by 0.067. IT2a has no such openings. Two more paragraphs change under U5 (para 18 and 42), with no
number moving.

Under the blind choice, four checks fail, all in ZL core (`checks.csv`, `plan-defect` rows):

| Case | Recount | Published |
|---|---:|---:|
| exact null mean (`pass1_compare.tsv:23`) | 2.5921 | 2.694 |
| null mean, 200k draws (`pass1_compare.tsv:30`) | 2.5903 | 2.694 |
| exact null mean, 200k-draw table (`pass1_compare.tsv:31`) | 2.5921 | 2.694 |
| p, 200k draws (`pass1_compare.tsv:33`) | .7546 | .7762 |

The task rule treats this as a plan defect, not a refutation. The verdict is judged under T625's convention.
Neither convention changes any count, any pair number, or any conclusion: every p stays above .5.

## Sensitivity

A grid of comma split or join, `[a:b]` choice, `?` skip or gap, and glyph units or characters
(`pass1_results.tsv`, rows `grid`) gives 1 whole match in both readings throughout. Core matches
stay at 2 (ZL) and 3 (IT2a). Joining commas is the only choice that moves pair counts (ZL core 283).
It lowers the ZL core exact mean to 2.027 and ZL whole to 1.041. This is exploratory.

## Not checked

The planted-cycle controls in T625 (false hits 0 of 20, 10 of 10 found) were not recomputed. The
hypothesis names only counts, null means and p values. The two readings are not independent
transcriptions of paragraph structure beyond their shared IVTFF markup.

## Files

- `plan.md`, `lock.txt`: the plan and the hashes of the pass-1 outputs
- `controls.csv`, `checks.csv`
- `pass1_*`: blind convention, with single-step variants and the 16-cell grid
- `pass2_*`: T625's convention, with `reviewed_cfg.json`
- `steps.tsv`: one-step effects on pairs, matches and exact means
- `scripts/t1107_recount.py`, `scripts/t1107_report.py`

Rerun, from `~/w710`, with outputs byte-identical to the files here:

```sh
nice -n 10 python3 -I -B scripts/t1107_recount.py dl/ivtff OUT controls
nice -n 10 python3 -I -B scripts/t1107_recount.py dl/ivtff OUT pass1
nice -n 10 python3 -I -B scripts/t1107_recount.py dl/ivtff OUT pass2   # needs OUT/reviewed_cfg.json
nice -n 10 python3 -I -B scripts/t1107_recount.py dl/ivtff OUT steps
python3 -I -B scripts/t1107_report.py OUT
```
