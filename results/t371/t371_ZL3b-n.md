## T371: which way does the vertical echo run? (voynich_20261028/data/ZL3b-n.txt)

Pairs: non-first word and the word straight above (d = 0), no-gap lines of one paragraph, sharing a first glyph. Bend = how much less typical a word's first glyph is for the rest of the word than in chance matches (log P(first glyph | rest), centred per glyph; null: T357 permutation, 1000 draws). Injected controls copy first glyphs at p = 0.0191 per pair, the rate that gives the Voynich's excess.

| Text | Pairs | Same first glyph | O/E | Excess | z | Lower word bend | z | Upper word bend | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A+B | 19984 | 3574 | 1.10 | +319 | 6.9 | +0.027 | 2.2 | -0.008 | -0.7 |
| Voynich A | 5142 | 832 | 1.07 | +55 | 2.6 | +0.050 | 1.9 | -0.012 | -0.5 |
| Voynich B | 14842 | 2742 | 1.11 | +265 | 6.4 | +0.014 | 1.0 | +0.002 | 0.2 |
| Latin Bible in the Voynich's lines, plain | 19984 | 1495 | 1.03 | +47 | 1.4 | +0.024 | 1.4 | -0.008 | -0.5 |
| Latin Bible in the Voynich's lines, perseveration | 19984 | 1859 | 1.25 | +368 | 10.7 | +0.474 | 18.1 | -0.011 | -0.6 |
| Latin Bible in the Voynich's lines, both directions | 19984 | 1849 | 1.24 | +363 | 10.9 | +0.295 | 11.6 | +0.208 | 8.9 |
| T331 generator B, seed 7, plain | 16277 | 2410 | 1.02 | +39 | 1.2 | -0.002 | -0.1 | -0.017 | -1.4 |
| T331 generator B, seed 7, perseveration | 16277 | 2680 | 1.08 | +200 | 5.7 | +0.141 | 8.6 | -0.016 | -1.1 |
| T331 generator B, seed 7, both directions | 16277 | 2668 | 1.09 | +213 | 6.1 | +0.072 | 4.7 | +0.063 | 4.0 |

Where the echo sits (same rows; exclusive classes of the pair, observed, O/E, excess, z):

| Text | Exact word | One edit | First glyph only |
|---|---|---|---|
| Voynich A+B | 236 (1.44, +72, z 6.2) | 806 (1.21, +137, z 6.0) | 2863 (1.06, +160, z 3.8) |
| Voynich A | 50 (1.23, +9, z 1.8) | 184 (1.06, +11, z 0.9) | 684 (1.05, +32, z 1.7) |
| Voynich B | 186 (1.51, +63, z 5.8) | 622 (1.25, +125, z 6.1) | 2179 (1.06, +129, z 3.4) |
| Latin Bible in the Voynich's lines, plain | 159 (1.19, +25, z 2.3) | 95 (0.95, -5, z -0.6) | 1263 (1.02, +26, z 0.8) |
| Latin Bible in the Voynich's lines, perseveration | 158 (1.22, +28, z 2.8) | 96 (0.93, -7, z -0.7) | 1628 (1.27, +343, z 10.8) |
| Latin Bible in the Voynich's lines, both directions | 156 (1.20, +26, z 2.6) | 104 (1.00, -0, z -0.0) | 1614 (1.26, +334, z 10.6) |
| T331 generator B, seed 7, plain | 60 (0.97, -2, z -0.3) | 227 (0.94, -14, z -1.1) | 2207 (1.02, +39, z 1.2) |
| T331 generator B, seed 7, perseveration | 61 (1.00, -0, z -0.0) | 232 (0.96, -10, z -0.8) | 2470 (1.09, +195, z 5.7) |
| T331 generator B, seed 7, both directions | 58 (0.97, -2, z -0.3) | 234 (0.96, -9, z -0.7) | 2461 (1.09, +208, z 6.2) |

- Rule, fixed before the run: each plain control must show z < 2 for both bends, each perseveration control lower z >= 3 and upper z < 2, each two-way control both z >= 2, else control-failed. Then Voynich A+B: supported (glancing up) if lower z >= 3 and upper z < 2; refuted (line-for-line exemplar) if both z >= 2 or upper z >= 3; abstain if both z < 2; else undecided. A and B rows and the class table are descriptive.
- Verdict: undecided
