## T384b: commonest words exempt from the junction? (voynich_20261028/data/ZL3b-n.txt)

In-line pairs; rests seen >= 10 times with >= 2 first glyphs, thirds of token mass (H, M, L). share = junction gain / first-glyph entropy given the rest, cross-fitted on page halves. rho = share(H) / share(L). Surrogates: 5 seeds each; Voynich interval: 300 page bootstraps.

### Layout A: 8664 pairs; class tokens H 2104 (5 rests: aiin, ol, y, or, ey), M 1964 (21 rests), L 2021 (95 rests)

| Text | rho = share(H) / share(L) |
|---|---|
| Surrogate, uniform junction (5 seeds) | 0.83, 0.67, 0.69, 0.93, 0.91 |
| Surrogate, H exempt (5 seeds) | -1.00, -1.11, -0.83, -0.60, -0.72 |
| Voynich | 1.83 (95% 1.11 to 4.72) |

Voynich shares: H 0.031, M 0.030, L 0.017.

- Controls pass. Verdict (A): common words bend more

### Layout B: 19796 pairs; class tokens H 5212 (12 rests: edy, l, r, ey, aiin, ol, iin, ar), M 5147 (32 rests), L 5091 (185 rests)

| Text | rho = share(H) / share(L) |
|---|---|
| Surrogate, uniform junction (5 seeds) | 1.01, 1.06, 1.43, 0.90, 0.93 |
| Surrogate, H exempt (5 seeds) | -1.00, -0.89, -1.03, -0.90, -0.97 |
| Voynich | 1.01 (95% 0.71 to 1.40) |

Voynich shares: H 0.042, M 0.038, L 0.041.

- Controls pass. Verdict (B): uniform (common words bend like rare ones)

- Rule (posted on #28 before the run): exempt if rho < midpoint of the two surrogate means and its upper bound < the uniform minimum; uniform if rho > midpoint and its lower bound > the exempt maximum; common words bend more if the lower bound > the uniform maximum; else undecided. Controls: every exempt seed below every uniform seed, means >= .5 apart.