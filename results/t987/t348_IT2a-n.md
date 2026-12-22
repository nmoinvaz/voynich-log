## T348: same first glyph as the word above (voynich_20261028/data/IT2a-n.txt)

Consecutive lines of one paragraph. Same-first-glyph O/E and z; the null permutes the lower word's first glyph within the page, 1000 permutations. Pages split at random into halves (seed 348).

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line openings (control) | 3277 | 0.40 | -17.2 | 0.37, -12.6 | 0.43, -11.6 |
| Post-gap openings | 465 | 0.61 | -5.7 | 0.54, -4.3 | 0.67, -3.4 |
| Word straight above (no-gap lines) | 19328 | 1.11 | 7.4 | 1.12, 5.6 | 1.11, 4.7 |
| Same word index (no-gap lines) | 18077 | 1.07 | 5.0 | 1.11, 5.1 | 1.04, 1.8 |
| Word half a line to the right (no-gap lines) | 19328 | 1.01 | 0.7 | 0.99, -0.6 | 1.04, 1.7 |

- Rule, fixed before the run: control passes if line openings reach O/E <= 0.5 and z <= -5 in both halves. General if the word straight above gives O/E <= 0.85 and z <= -3 in both halves; block-specific if it gives O/E >= 0.95 or z > -2 in both halves while post-gap openings give O/E <= 0.8 and z <= -2 in both; else undecided.
- Verdict: block-specific: only post-gap openings avoid the glyph above; other words do not
