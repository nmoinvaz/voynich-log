## T386 test 9: copied runs from the line above (IT2a-n.txt)

Triples of consecutive lines in one paragraph: 2560. u = share of lower words found in the upper line; continuation c = share of matched lower words whose next word is the upper match's next word. K = c(line above) - c(two lines above).

| Text | Model | Rate | u1 - u2 | K | K range over seeds |
|---|---|---:|---:|---:|---|
| Voynich, lines shuffled within page | plain |  | -0.0024 | +0.0046 |  |
| Voynich, lines shuffled within page | G | 0.013 | +0.0087 | +0.0036 | +0.0006 to +0.0060 |
| Voynich, lines shuffled within page | C | 0.039 | +0.0081 | +0.1131 | +0.1033 to +0.1234 |
| Latin Bible in the Voynich's lines | plain |  | -0.0063 | -0.0337 |  |
| Latin Bible in the Voynich's lines | G | 0.014 | +0.0045 | -0.0350 | -0.0397 to -0.0318 |
| Latin Bible in the Voynich's lines | C | 0.038 | +0.0044 | +0.0426 | +0.0311 to +0.0549 |
| German Bible in the Voynich's lines | plain |  | +0.0058 | -0.0123 |  |
| German Bible in the Voynich's lines | G | 0.015 | +0.0167 | -0.0160 | -0.0199 to -0.0094 |
| German Bible in the Voynich's lines | C | 0.038 | +0.0157 | +0.0341 | +0.0283 to +0.0413 |
| Voynich (IT2a-n.txt) | real | | +0.0101 | -0.0051 | 95% CI -0.0159 to +0.0057 |

Voynich: u1 0.0818, u2 0.0717; continuation c1 0.0262 (1410 matched words), c2 0.0314 (1243).
Run share estimate (K - G mean) / (C mean - G mean) on the shuffled-Voynich base: -0.08.
Lower lines opening with the upper line's first two words: lag 1 1, lag 2 1; with its last two words: lag 1 1, lag 2 0.

- Controls (each base: every C seed above every G seed, mean gap >= 3 x Voynich bootstrap SE 0.0055): Voynich, lines shuffled within page: pass, Latin Bible in the Voynich's lines: pass, German Bible in the Voynich's lines: pass
- Threshold: midpoint of G and C means on the shuffled-Voynich base = +0.0583.
- Rule, fixed before the run: supported if the Voynich's K CI excludes 0 and K >= the midpoint; refuted if the CI's upper bound is below the midpoint; else undecided. Both transcriptions.
- Verdict: refuted: the line-above echo is not mainly copied runs
