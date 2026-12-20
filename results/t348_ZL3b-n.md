## T348: same first glyph as the word above (voynich_20261028/data/ZL3b-n.txt)

Consecutive lines of one paragraph. Same-first-glyph O/E and z; the null permutes the lower word's first glyph within the page, 1000 permutations. Pages split at random into halves (seed 348).

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line openings (control) | 3311 | 0.41 | -16.7 | 0.37, -12.3 | 0.46, -11.2 |
| Post-gap openings | 452 | 0.60 | -5.5 | 0.50, -4.8 | 0.70, -2.9 |
| Word straight above (no-gap lines) | 19984 | 1.11 | 7.0 | 1.13, 6.4 | 1.08, 3.7 |
| Same word index (no-gap lines) | 18500 | 1.06 | 4.0 | 1.08, 3.8 | 1.04, 1.7 |
| Word half a line to the right (no-gap lines) | 19984 | 1.02 | 1.3 | 1.01, 0.4 | 1.04, 1.7 |

- Rule, fixed before the run: control passes if line openings reach O/E <= 0.5 and z <= -5 in both halves. General if the word straight above gives O/E <= 0.85 and z <= -3 in both halves; block-specific if it gives O/E >= 0.95 or z > -2 in both halves while post-gap openings give O/E <= 0.8 and z <= -2 in both; else undecided.
- Verdict: block-specific: only post-gap openings avoid the glyph above; other words do not
