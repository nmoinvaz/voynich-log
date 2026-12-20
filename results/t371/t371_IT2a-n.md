## T371: which way does the vertical echo run? (voynich_20261028/data/IT2a-n.txt)

Pairs: non-first word and the word straight above (d = 0), no-gap lines of one paragraph, sharing a first glyph. Bend = how much less typical a word's first glyph is for the rest of the word than in chance matches (log P(first glyph | rest), centred per glyph; null: T357 permutation, 1000 draws). Injected controls copy first glyphs at p = 0.0209 per pair, the rate that gives the Voynich's excess.

| Text | Pairs | Same first glyph | O/E | Excess | z | Lower word bend | z | Upper word bend | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A+B | 19328 | 3561 | 1.10 | +337 | 7.4 | +0.002 | 0.1 | -0.026 | -2.1 |
| Voynich A | 4665 | 784 | 1.08 | +56 | 2.8 | +0.066 | 2.6 | -0.029 | -1.2 |
| Voynich B | 14663 | 2777 | 1.11 | +281 | 7.0 | -0.018 | -1.3 | -0.013 | -1.0 |
| Latin Bible in the Voynich's lines, plain | 19328 | 1443 | 1.03 | +44 | 1.3 | -0.024 | -1.5 | -0.015 | -1.0 |
| Latin Bible in the Voynich's lines, perseveration | 19328 | 1815 | 1.26 | +373 | 11.4 | +0.446 | 18.0 | -0.016 | -0.8 |
| Latin Bible in the Voynich's lines, both directions | 19328 | 1786 | 1.24 | +342 | 10.0 | +0.190 | 8.4 | +0.195 | 8.6 |
| T331 generator B, seed 7, plain | 16277 | 2410 | 1.02 | +38 | 1.1 | -0.001 | -0.1 | -0.018 | -1.4 |
| T331 generator B, seed 7, perseveration | 16277 | 2687 | 1.09 | +216 | 6.2 | +0.150 | 9.1 | -0.023 | -1.7 |
| T331 generator B, seed 7, both directions | 16277 | 2701 | 1.09 | +230 | 6.4 | +0.072 | 4.6 | +0.063 | 4.2 |

Where the echo sits (same rows; exclusive classes of the pair, observed, O/E, excess, z):

| Text | Exact word | One edit | First glyph only |
|---|---|---|---|
| Voynich A+B | 227 (1.37, +62, z 5.1) | 786 (1.22, +141, z 6.1) | 2873 (1.07, +192, z 4.6) |
| Voynich A | 50 (1.19, +8, z 1.5) | 167 (1.06, +9, z 0.8) | 645 (1.06, +37, z 1.9) |
| Voynich B | 177 (1.44, +54, z 5.3) | 619 (1.27, +132, z 6.4) | 2228 (1.07, +154, z 4.2) |
| Latin Bible in the Voynich's lines, plain | 158 (1.15, +20, z 1.9) | 95 (1.02, +2, z 0.2) | 1218 (1.02, +23, z 0.7) |
| Latin Bible in the Voynich's lines, perseveration | 159 (1.19, +25, z 2.5) | 100 (1.04, +4, z 0.4) | 1583 (1.27, +341, z 11.2) |
| Latin Bible in the Voynich's lines, both directions | 158 (1.19, +25, z 2.4) | 102 (1.04, +4, z 0.4) | 1554 (1.25, +310, z 9.8) |
| T331 generator B, seed 7, plain | 60 (0.97, -2, z -0.3) | 227 (0.94, -14, z -1.1) | 2207 (1.02, +39, z 1.2) |
| T331 generator B, seed 7, perseveration | 64 (1.03, +2, z 0.2) | 226 (0.94, -14, z -1.1) | 2475 (1.09, +210, z 6.2) |
| T331 generator B, seed 7, both directions | 61 (1.00, +0, z 0.0) | 234 (0.96, -9, z -0.7) | 2489 (1.10, +222, z 6.5) |

- Rule, fixed before the run: each plain control must show z < 2 for both bends, each perseveration control lower z >= 3 and upper z < 2, each two-way control both z >= 2, else control-failed. Then Voynich A+B: supported (glancing up) if lower z >= 3 and upper z < 2; refuted (line-for-line exemplar) if both z >= 2 or upper z >= 3; abstain if both z < 2; else undecided. A and B rows and the class table are descriptive.
- Verdict: undecided (abstain): the echo does not bend spellings, so this test cannot tell
