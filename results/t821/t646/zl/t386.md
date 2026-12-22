## T386 test 9: copied runs from the line above (ZL3b-n.txt)

Triples of consecutive lines in one paragraph: 2600. u = share of lower words found in the upper line; continuation c = share of matched lower words whose next word is the upper match's next word. K = c(line above) - c(two lines above).

| Text | Model | Rate | u1 - u2 | K | K range over seeds |
|---|---|---:|---:|---:|---|
| Voynich, lines shuffled within page | plain |  | -0.0031 | +0.0033 |  |
| Voynich, lines shuffled within page | G | 0.014 | +0.0079 | +0.0045 | +0.0017 to +0.0084 |
| Voynich, lines shuffled within page | C | 0.041 | +0.0075 | +0.1129 | +0.1035 to +0.1254 |
| Latin Bible in the Voynich's lines | plain |  | -0.0045 | -0.0225 |  |
| Latin Bible in the Voynich's lines | G | 0.014 | +0.0065 | -0.0242 | -0.0274 to -0.0208 |
| Latin Bible in the Voynich's lines | C | 0.039 | +0.0065 | +0.0569 | +0.0468 to +0.0706 |
| German Bible in the Voynich's lines | plain |  | +0.0067 | -0.0060 |  |
| German Bible in the Voynich's lines | G | 0.015 | +0.0176 | -0.0108 | -0.0149 to -0.0070 |
| German Bible in the Voynich's lines | C | 0.043 | +0.0179 | +0.0473 | +0.0370 to +0.0576 |
| Voynich (ZL3b-n.txt) | real | | +0.0103 | -0.0058 | 95% CI -0.0177 to +0.0053 |

Voynich: u1 0.0814, u2 0.0711; continuation c1 0.0264 (1437 matched words), c2 0.0322 (1272).
Run share estimate (K - G mean) / (C mean - G mean) on the shuffled-Voynich base: -0.09.
Lower lines opening with the upper line's first two words: lag 1 1, lag 2 1; with its last two words: lag 1 1, lag 2 0.

- Controls (each base: every C seed above every G seed, mean gap >= 3 x Voynich bootstrap SE 0.0058): Voynich, lines shuffled within page: pass, Latin Bible in the Voynich's lines: pass, German Bible in the Voynich's lines: pass
- Threshold: midpoint of G and C means on the shuffled-Voynich base = +0.0587.
- Rule, fixed before the run: supported if the Voynich's K CI excludes 0 and K >= the midpoint; refuted if the CI's upper bound is below the midpoint; else undecided. Both transcriptions.
- Verdict: refuted: the line-above echo is not mainly copied runs
