# T686: Does Timm's generator in its own lines make directed opening pairs?

**No.** The verdict is **Voynich-specific against it**: 4,800 lines of the generator give 60 powered pairs and
0 excess pairs. The Voynich has 10 (ZL3b), 7 (GC2a) and 8 (IT2a). The hypothesis that a copying generator working
from the line above makes these pairs is not supported for this generator.

Plan: `plan.md`, committed before any pair count, ratio or MI of the longer text. Full pair tables: `tables.md`.

## Rule

| Criterion | Needed | Found | Result |
|---|---|---|---|
| Port check | first 1,200 lines reproduce T389's file | byte for byte | pass |
| Powered pairs | at least 16 | 60 of 116 eligible | pass |
| Excess pairs | 7 or more shared, under 3 Voynich-specific | 0 | Voynich-specific against it |

## Text

T458's port unchanged, seeds 19, 1, 2, 3 at 1,200 lines each. Each run is cut into its own 29-line pages.
A longer single run cannot pass the byte check: the program closes a paragraph on the last line asked for, so a
seed 19 run of 2,800 or 4,800 lines differs from the stored file at line 1,200.

| Measure, first 1,200 lines | Generated | Stored (T389) |
|---|---:|---:|
| Lines | 1200 | 1200 |
| Words | 10832 | 10832 |
| Types | 2228 | 2228 |
| Mean word length (characters) | 4.705 | 4.705 |
| Mean line length (characters) | 50.49 | 50.49 |

Hashes of the text and of the coded openings are in `check.json`. Neither is committed.

## Controls

| Control | Expected | Found | Result |
|---|---|---|---|
| First 1,200 lines, coded | T677's stored entry | equal | pass |
| First 1,200 lines, gate | T677's gate entry, 13 powered | equal, 13 | pass |
| Voynich ZL3b gate | 51 powered (T658) | 51 | pass |
| Voynich ZL3b, GC2a, IT2a scores | T658's tables | 89 rows each, 0 differ | pass |
| Voynich same-opening O/E | .387 A, .579 B (T677) | .387, .579 | pass |
| Voynich opening MI z | 16.15 A, 15.05 B (T586) | 16.15, 15.05 | pass |

## Gate

| Text | Paragraphs | Lines | Eligible | Powered | Gate | Clean shuffles with no call |
|---|---:|---:|---:|---:|---|---:|
| Timm 4,800 lines | 168 | 4800 | 116 | 60 | pass | 20/20 |
| Timm 4,800 lines, own paragraphs (beside) | 947 | 4800 | 90 | 36 | pass | 20/20 |
| First 1,200 lines (control) | 42 | 1200 | 64 | 13 | set aside | 20/20 |
| Voynich ZL3b (control) | 712 | 4023 | 89 | 51 | pass | 19/20 |

## Scores

| Text | Eligible | Powered | Excess pairs | Shortages kept | Shortages displaced |
|---|---:|---:|---:|---:|---:|
| Voynich ZL3b | 89 | 51 | 10 | 0 | 4 |
| Voynich GC2a | 89 | — | 7 | 0 | 3 |
| Voynich IT2a | 89 | — | 8 | 0 | 3 |
| Timm 4,800 lines | 116 | 60 | 0 | 2 | 0 |
| Timm 4,800 lines, own paragraphs | 90 | 36 | 0 | 0 | 0 |

## Excess pairs

Above→below, observed/expected.

| Text | Pairs |
|---|---|
| Voynich ZL3b | ch→t 13/6.7, s→p 14/8.0, q→ch 63/37.1, q→sh 52/31.8, o→q 130/93.4, o→t 37/27.0, d→q 119/87.4, y→d 114/89.1, y→o 94/73.9, s→q 75/59.5 |
| Voynich GC2a | q→ch 62/38.7, q→sh 50/32.4, o→q 128/93.0, d→q 115/87.5, y→o 93/71.1, s→q 74/57.0, y→d 107/85.8 |
| Voynich IT2a | ch→t 12/5.7, q→ch 62/35.8, q→sh 53/32.8, o→q 134/95.7, d→q 123/90.3, y→o 90/69.5, s→q 76/59.0, y→d 110/85.5 |
| Timm, both cuts | none |

Shortages kept in the page-cut text: k→p 5/20.6 and p→k 6/22.9. Neither appears with the generator's own
paragraphs.

Nearest to passing in the page-cut text:

| Pair | Observed | Expected | O/E | BH-p |
|---|---:|---:|---:|---:|
| o→p | 66 | 46.7 | 1.41 | .056 |
| p→ch | 115 | 93.2 | 1.23 | .056 |
| ch→k | 103 | 82.3 | 1.25 | .086 |
| k→a | 80 | 62.9 | 1.27 | .086 |

The level is fixed at .05. None of the four is one of the seven.

## The seven Voynich pairs

O/E, with the gate's plants found out of 20 in brackets. 16 or more is powered. None passes in the generator text;
all pass in the three Voynich readings.

| Pair | Voynich ZL3b | GC2a | IT2a | Timm, pages | Timm, own paragraphs |
|---|---:|---:|---:|---:|---:|
| y→o | 1.27 [20] | 1.31 | 1.29 | 0.95 [20] | 0.98 [20] |
| y→d | 1.28 [20] | 1.25 | 1.29 | 0.69 [0] | 0.84 [20] |
| o→q | 1.39 [20] | 1.38 | 1.40 | 1.24 [20] | 1.17 [20] |
| d→q | 1.36 [20] | 1.31 | 1.36 | 0.99 [0] | 1.14 [1] |
| s→q | 1.26 [20] | 1.30 | 1.29 | not eligible | not eligible |
| q→ch | 1.70 [20] | 1.60 | 1.73 | 0.80 [20] | 1.03 [20] |
| q→sh | 1.63 [20] | 1.54 | 1.62 | 0.95 [0] | 1.01 [20] |

Limits of the zero:

- On pages, only y→o, o→q and q→ch of the seven are powered. Counts vary more within a 29-line page than within
  the generator's short paragraphs, so the same 1.7× plant for y→d, d→q and q→sh is not significant there.
- d→q has no power on either cut, and s→q is not eligible.
- The plant is 1.7× expected. The Voynich's y→o, y→d, o→q, d→q and s→q excesses have O/E 1.25 to 1.40, so power
  to find an effect of that size in the generator is lower than the gate count suggests.

## Same-opening O/E and opening MI z

All adjacent lines on a page. MI is the plug-in value, which is biased upward in small samples, so compare z.
z also grows with the number of pairs.

| Text | Line pairs | Same-opening O/E | MI (bits) | MI z |
|---|---:|---:|---:|---:|
| Voynich A | 1443 | 0.387 | 0.273 | 16.15 |
| Voynich B | 2384 | 0.579 | 0.186 | 15.05 |
| Timm 4,800 lines | 4632 | 0.991 | 0.110 | 10.29 |
| seed 19 | 1158 | 1.036 | 0.143 | 2.37 |
| seed 1 | 1158 | 0.987 | 0.174 | 5.04 |
| seed 2 | 1158 | 0.954 | 0.180 | 3.62 |
| seed 3 | 1158 | 0.985 | 0.205 | 3.05 |

Adjacent openings in the generator are not independent (MI z 10.3 pooled). Part of that may come from its
paragraph starts falling inside pages; this run did not separate it. It does not avoid repeating the opening
(O/E .99), and no above→below pair passes as an excess.

## Run

| Step | Command | Exit |
|---|---|---:|
| Gate | `t686_run.py . BIBLES WORK DL gate` (`gate.log`) | 0 |
| Score | `t686_run.py . BIBLES WORK DL score` (`score.log`) | 0 |

`dl/timm_gen` is missing on this machine. `Glyph.java` was fetched from Timm's repository at T458's pinned commit;
its sha256 (`plan.md`) equals the copy vendored in `voynich-research`.
