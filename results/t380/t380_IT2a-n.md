## T380: is the line-break reset an artifact of positional forms? (voynich_20261028/data/IT2a-n.txt)

Junction z (T328 method, 200 permutations within page) across line breaks and stems; 'unmarked' keeps pairs whose left glyph is not ['m'] and right glyph not ['d', 's', 't', 'y'] (Latin controls: not M). In-line pairs on the same pages with the same restriction, matched in size, 100 samples.

| Text | Pairs | Kind | n | z | Matched in-line: 5th pct / median |
|---|---|---|---:|---:|---:|
| Latin in the Voynich's lines | all | line break | 3277 | 4.5 | 3.6 / 5.2 |
| Latin in the Voynich's lines | unmarked | line break | 3277 | 4.8 | 3.1 / 5.2 |
| Latin, line-final letter written M | all | line break | 3277 | 2.8 | 3.0 / 5.1 |
| Latin, line-final letter written M | unmarked | line break | 1963 | 3.0 | 1.4 / 3.1 |
| Voynich A+B | all | line break | 3277 | -1.3 | 35.3 / 38.8 |
| Voynich A+B | unmarked | line break | 1281 | -0.9 | 15.4 / 18.0 |
| Voynich A+B | all | plant stem | 769 | 0.9 | 6.3 / 8.3 |
| Voynich A+B | unmarked | plant stem | 445 | 0.2 | 3.4 / 5.9 |
| Voynich A | all | line break | 1304 | -0.7 | 9.2 / 12.3 |
| Voynich A | unmarked | line break | 607 | 0.8 | 5.1 / 7.5 |
| Voynich A | all | plant stem | 556 | 0.9 | 3.7 / 5.8 |
| Voynich A | unmarked | plant stem | 320 | 0.2 | 1.5 / 3.3 |
| Voynich B | all | line break | 1973 | 0.1 | 34.9 / 39.8 |
| Voynich B | unmarked | line break | 674 | -0.0 | 14.7 / 19.4 |
| Voynich B | all | plant stem | 213 | 2.2 | 3.1 / 5.0 |
| Voynich B | unmarked | plant stem | 125 | 0.2 | 2.3 / 4.3 |

- Rule, fixed before the run: controls must show a plain Latin junction across breaks (z >= 3); with M planted, all pairs must fall below the matched in-line 5th percentile and the unmarked pairs must reach z >= 3 and that pair's own 5th percentile; else control-failed. Voynich A+B line breaks, unmarked pairs: undecided if matched in-line median z < 4; supported (the reset was the forms) if z >= 3 and >= the matched 5th percentile; refuted (the reset is the pen's) if z < 2; else undecided. Stems, A and B rows are descriptive.
- Verdict: control-failed
