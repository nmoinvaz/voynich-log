## T355: first glyph of the word straight above (voynich_20261028/data/IT2a-n.txt)

No-gap consecutive lines of one paragraph; each non-first lower word against the upper word d words from the one above its start. Null: lower word permuted within (page, fifth of the line), 1000 permutations. Pages split at random into halves (seed 355).

| d (words from straight above) | n | Same first glyph O/E | z | Half 1: O/E, z | Half 2: O/E, z | Same whole word O/E | z |
|---:|---:|---:|---:|---|---|---:|---:|
| -2 | 15355 | 1.01 | 0.7 | 1.03, 1.3 | 0.99, -0.3 | 1.29 | 3.6 |
| -1 | 18135 | 1.02 | 1.2 | 1.02, 0.8 | 1.02, 0.9 | 0.71 | -4.6 |
| +0 | 19328 | 1.03 | 2.4 | 1.04, 2.1 | 1.03, 1.6 | 0.51 | -11.0 |
| +1 | 17860 | 0.97 | -2.3 | 0.97, -1.3 | 0.96, -2.0 | 0.49 | -11.3 |
| +2 | 15857 | 1.05 | 3.5 | 1.04, 1.6 | 1.07, 3.3 | 0.72 | -4.5 |

- Rule, fixed before the run: supported if d = 0 gives O/E >= 1.05, z >= 3 and a higher O/E than d = +-2, in both halves; refuted if d = 0 gives z < 2 in both halves; else undecided.
- Verdict: undecided
