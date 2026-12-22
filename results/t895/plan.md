# T895 plan: neighbor likeness with word frequency held

Issue #498, script `scripts/t895_run.py`, seed `Random(f"895:{label}")`. Written before any observed neighbor statistic on the manuscript.

## Question

T879 asks what accounts for F959's frequency link. This holds frequency still and asks whether neighboring words are still alike in length, first glyph, last glyph or gallows kind. Each arm has its own verdict.

## Data

T865's reader: P lines, A and B folio pages (fRos out), drawing gaps and commas as word spaces, words of a-z only. ZL3b and IT2a, A and B pooled per reading. Adjacent pairs are within a line. Glyph tokens are ch, sh or one letter. A pair of identical or edit-distance-1 words is dropped from the manuscript order and from every draw.

## Null

Words are exchanged only within page by frequency band by line position (first, last, middle). The band is the bit length of the word type's count in its Currier language, so frequency is held to within a factor of two. A word alone in its stratum never moves. 10,000 draws.

## Arms and bars

| arm | statistic | bar | plant q |
|---|---|---|---|
| length | correlation of glyph lengths, above the null mean | .02 | .20 |
| first | share of pairs with the same first glyph, over the null share, minus 1 | .05 | .03 |
| last | same for the last glyph | .05 | .06 |
| gallows | same for pairs sharing a gallows kind (p/f, t or k) | .05 | .06 |

## Verdict words, per arm

- supported: excess >= bar and one-sided p <= .001, in both readings.
- refuted: excess + 1.645 null sd < bar, in both readings.
- undecided: otherwise.
- control-failed: the arm's gate fails in either reading. Its observed statistic is not computed. The other arms proceed.

## Gate, per arm and reading, before any manuscript statistic

200 copies each.

- Plant: on a shuffled copy, for a share q of adjacent pairs, swap the second word with one from the same stratum that shares the feature. Called (excess >= bar and p <= .001) at least 180 times.
- Shuffled copies called at most 4 times.
- Shuffled copies reaching the refuted band at least 160 times.

## Beside, no verdict

- 190 Bible stretches (19 languages, sizes 11,200 and 23,000, T884's XML reader, 400-word pseudo-pages, verses as lines). Length and first and last letter, in letters. 2,000 draws, to keep the run short.
- Frequency not held (page by line position only).
- Near pairs kept.
- A and B apart.
- p/f, t and k apart.
- Three Timm texts from T795 and the Naibbe ciphertext, 400-word pseudo-pages.
- Added to the filed list: exact type count held instead of the band, to show whether the band's factor of two matters.

## Pilot

`scripts/t895_pilot.py`, plants and shuffled copies only, plus 30 Bible stretches. Plants were called 98 to 100 of 100. Shuffled copies were called 0 of 200 and reached the refuted band 193 to 200 times.
