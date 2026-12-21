## T384b: commonest words exempt from the junction? (voynich_20261028/data/IT2a-n.txt)

In-line pairs; rests seen >= 10 times with >= 2 first glyphs, thirds of token mass (H, M, L). share = junction gain / first-glyph entropy given the rest, cross-fitted on page halves. rho = share(H) / share(L). Surrogates: 5 seeds each; Voynich interval: 300 page bootstraps.

### Layout A: 8662 pairs; class tokens H 2125 (5 rests: aiin, ol, y, or, ey), M 1963 (22 rests), L 1972 (92 rests)

| Text | rho = share(H) / share(L) |
|---|---|
| Surrogate, uniform junction (5 seeds) | 1.16, 1.06, 0.79, 1.24, 0.98 |
| Surrogate, H exempt (5 seeds) | -0.83, -0.76, -0.67, -0.87, -1.00 |
| Voynich | 1.07 (95% 0.64 to 2.35) |

Voynich shares: H 0.022, M 0.025, L 0.020.

- Controls pass. Verdict (A): uniform (common words bend like rare ones)

### Layout B: 19935 pairs; class tokens H 5427 (13 rests: edy, l, r, ey, aiin, ol, iin, ar), M 5031 (32 rests), L 5143 (195 rests)

| Text | rho = share(H) / share(L) |
|---|---|
| Surrogate, uniform junction (5 seeds) | 1.07, 1.05, 0.83, 0.92, 0.90 |
| Surrogate, H exempt (5 seeds) | -1.03, -0.93, -0.94, -0.91, -0.78 |
| Voynich | 0.98 (95% 0.67 to 1.43) |

Voynich shares: H 0.041, M 0.036, L 0.042.

- Controls pass. Verdict (B): uniform (common words bend like rare ones)

- Rule (posted on #28 before the run): exempt if rho < midpoint of the two surrogate means and its upper bound < the uniform minimum; uniform if rho > midpoint and its lower bound > the exempt maximum; common words bend more if the lower bound > the uniform maximum; else undecided. Controls: every exempt seed below every uniform seed, means >= .5 apart.