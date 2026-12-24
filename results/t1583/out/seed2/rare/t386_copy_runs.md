## T386 test 9: copied runs from the line above (ZL3b-n.txt)

Triples of consecutive lines in one paragraph: 2600. u = share of lower words found in the upper line; continuation c = share of matched lower words whose next word is the upper match's next word. K = c(line above) - c(two lines above).

| Text | Model | Rate | u1 - u2 | K | K range over seeds |
|---|---|---:|---:|---:|---|
| Voynich, lines shuffled within page | plain |  | -0.0031 | +0.0033 |  |
| Voynich, lines shuffled within page | G | 0.013 | +0.0077 | +0.0035 | -0.0010 to +0.0080 |
| Voynich, lines shuffled within page | C | 0.041 | +0.0075 | +0.1127 | +0.1033 to +0.1195 |
| Latin Bible in the Voynich's lines | plain |  | -0.0062 | -0.0253 |  |
| Latin Bible in the Voynich's lines | G | 0.013 | +0.0043 | -0.0263 | -0.0292 to -0.0215 |
| Latin Bible in the Voynich's lines | C | 0.040 | +0.0048 | +0.0573 | +0.0484 to +0.0707 |
| German Bible in the Voynich's lines | plain |  | +0.0020 | -0.0200 |  |
| German Bible in the Voynich's lines | G | 0.015 | +0.0126 | -0.0250 | -0.0296 to -0.0205 |
| German Bible in the Voynich's lines | C | 0.042 | +0.0130 | +0.0334 | +0.0277 to +0.0412 |
| Voynich (ZL3b-n.txt) | real | | +0.0103 | -0.0058 | 95% CI -0.0177 to +0.0053 |

Voynich: u1 0.0813, u2 0.0710; continuation c1 0.0264 (1441 matched words), c2 0.0322 (1273).
Run share estimate (K - G mean) / (C mean - G mean) on the shuffled-Voynich base: -0.09.
Lower lines opening with the upper line's first two words: lag 1 1, lag 2 1; with its last two words: lag 1 1, lag 2 0.

- Controls (each base: every C seed above every G seed, mean gap >= 3 x Voynich bootstrap SE 0.0058): Voynich, lines shuffled within page: pass, Latin Bible in the Voynich's lines: pass, German Bible in the Voynich's lines: pass
- Threshold: midpoint of G and C means on the shuffled-Voynich base = +0.0581.
- Rule, fixed before the run: supported if the Voynich's K CI excludes 0 and K >= the midpoint; refuted if the CI's upper bound is below the midpoint; else undecided. Both transcriptions.
- Verdict: refuted: the line-above echo is not mainly copied runs
