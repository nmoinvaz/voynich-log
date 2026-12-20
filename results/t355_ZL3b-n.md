## T355: first glyph of the word straight above (voynich_20261028/data/ZL3b-n.txt)

No-gap consecutive lines of one paragraph; each non-first lower word against the upper word d words from the one above its start. Null: lower word permuted within (page, fifth of the line), 1000 permutations. Pages split at random into halves (seed 355).

| d (words from straight above) | n | Same first glyph O/E | z | Half 1: O/E, z | Half 2: O/E, z | Same whole word O/E | z |
|---:|---:|---:|---:|---|---|---:|---:|
| -2 | 15917 | 1.01 | 0.5 | 1.03, 1.2 | 0.99, -0.5 | 1.05 | 0.7 |
| -1 | 18732 | 1.02 | 1.1 | 1.01, 0.3 | 1.03, 1.4 | 0.73 | -4.4 |
| +0 | 19984 | 1.03 | 2.1 | 1.04, 2.0 | 1.02, 1.0 | 0.52 | -10.4 |
| +1 | 18380 | 0.97 | -1.8 | 0.97, -1.3 | 0.97, -1.2 | 0.48 | -11.8 |
| +2 | 16419 | 1.05 | 3.0 | 1.05, 2.1 | 1.05, 2.2 | 0.68 | -5.1 |

- Rule, fixed before the run: supported if d = 0 gives O/E >= 1.05, z >= 3 and a higher O/E than d = +-2, in both halves; refuted if d = 0 gives z < 2 in both halves; else undecided.
- Verdict: refuted: the excess goes away once position in the line is held
