## T358: vertical echo of the first glyph, with controls (voynich_20261028/data/ZL3b-n.txt)

Same first glyph, non-first lower word vs the upper word d words from the one above its start; no-gap lines of one paragraph. Null as T357 (no self-matches; page, fifth of the line, class), 1000 permutations. Peak = O/E at d = 0 minus the mean at d = +-2.

| Text | n (d = 0) | d = -2 | d = -1 | d = 0 | d = +1 | d = +2 | z at d = 0 | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A+B | 19984 | 1.02 | 1.04 | 1.10 | 1.04 | 1.07 | 7.1 | +0.053 |
| Voynich A | 5142 | 0.99 | 0.98 | 1.07 | 1.00 | 1.09 | 2.6 | +0.031 |
| Voynich B | 14842 | 1.02 | 1.06 | 1.11 | 1.05 | 1.07 | 6.3 | +0.059 |
| Latin Bible in the Voynich's lines | 19984 | 1.02 | 0.98 | 1.03 | 1.05 | 1.00 | 1.4 | +0.021 |
| Italian Bible in the Voynich's lines | 19984 | 1.07 | 1.02 | 1.06 | 1.04 | 1.10 | 2.4 | -0.028 |
| German Bible in the Voynich's lines | 19984 | 1.04 | 1.07 | 1.02 | 1.01 | 1.07 | 1.0 | -0.031 |
| T331 generator A, seed 7 | 7950 | 0.97 | 1.02 | 0.98 | 1.01 | 0.98 | -0.7 | +0.011 |
| T331 generator A, seed 8 | 7968 | 1.00 | 1.02 | 1.00 | 0.98 | 1.02 | -0.1 | -0.009 |
| T331 generator A, seed 9 | 7970 | 1.04 | 0.99 | 1.00 | 1.02 | 0.96 | 0.2 | +0.005 |
| T331 generator B, seed 7 | 16277 | 1.01 | 1.00 | 1.02 | 1.01 | 0.99 | 1.1 | +0.016 |
| T331 generator B, seed 8 | 16242 | 1.00 | 1.01 | 1.01 | 1.02 | 1.01 | 0.4 | +0.002 |
| T331 generator B, seed 9 | 16265 | 1.02 | 0.99 | 0.99 | 0.98 | 1.01 | -0.7 | -0.025 |

- Rule, fixed before the run: supported if the Voynich A+B peak is >= 0.05 with z >= 4 at d = 0 and every control's peak is under half of it; refuted if any control's peak reaches the Voynich's; else undecided. A and B rows are exploratory.
- Verdict: supported: the echo of the glyph straight above is a writing trait that layout and the generator lack
