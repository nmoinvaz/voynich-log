## T380: is the line-break reset an artifact of positional forms? (voynich_20261028/data/ZL3b-n.txt)

Junction z (T328 method, 200 permutations within page) across line breaks and stems; 'unmarked' keeps pairs whose left glyph is not ['m'] and right glyph not ['d', 's', 't', 'y'] (Latin controls: not M). In-line pairs on the same pages with the same restriction, matched in size, 5 samples.

| Text | Pairs | Kind | n | z | Matched in-line: 5th pct / median |
|---|---|---|---:|---:|---:|
| Latin in the Voynich's lines | all | line break | 3311 | 5.5 | 3.9 / 4.6 |
| Latin in the Voynich's lines | unmarked | line break | 3311 | 5.8 | 5.0 / 7.2 |
| Latin, line-final letter written M | all | line break | 3311 | 2.9 | 4.3 / 6.3 |
| Latin, line-final letter written M | unmarked | line break | 1994 | 3.7 | 1.9 / 4.4 |
| Voynich A+B | all | line break | 3311 | -1.5 | 40.6 / 41.2 |
| Voynich A+B | unmarked | line break | 1302 | -1.3 | 17.8 / 20.7 |
| Voynich A+B | all | plant stem | 732 | 1.4 | 6.7 / 9.7 |
| Voynich A+B | unmarked | plant stem | 419 | 0.7 | 4.8 / 7.3 |
| Voynich A | all | line break | 1323 | -1.2 | 11.8 / 15.2 |
| Voynich A | unmarked | line break | 614 | 0.7 | 5.4 / 10.7 |
| Voynich A | all | plant stem | 518 | 0.6 | 6.2 / 6.9 |
| Voynich A | unmarked | plant stem | 289 | -0.5 | 3.2 / 4.1 |
| Voynich B | all | line break | 1988 | -0.8 | 38.1 / 41.6 |
| Voynich B | unmarked | line break | 688 | -1.0 | 19.6 / 22.5 |
| Voynich B | all | plant stem | 214 | 2.8 | 3.2 / 4.3 |
| Voynich B | unmarked | plant stem | 130 | 1.0 | 2.9 / 6.1 |

- Rule, fixed before the run: controls must show a Latin junction across breaks (z >= 3), the planted M must at least halve it, and dropping M pairs must restore it (z >= 3); else control-failed. Voynich A+B line breaks, unmarked pairs: undecided if matched in-line median z < 4; supported (the reset was the forms) if z >= 3 and >= the matched 5th percentile; refuted (the reset is the pen's) if z < 2; else undecided. Stems, A and B rows are descriptive.
- Verdict: control-failed
