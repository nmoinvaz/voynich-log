## T380: is the line-break reset an artifact of positional forms? (voynich_20261028/data/ZL3b-n.txt)

Junction z (T328 method, 200 permutations within page) across line breaks and stems; 'unmarked' keeps pairs whose left glyph is not ['m'] and right glyph not ['d', 's', 't', 'y'] (Latin controls: not M). In-line pairs on the same pages with the same restriction, matched in size, 100 samples.

| Text | Pairs | Kind | n | z | Matched in-line: 5th pct / median |
|---|---|---|---:|---:|---:|
| Latin in the Voynich's lines | all | line break | 3311 | 5.5 | 3.7 / 5.5 |
| Latin in the Voynich's lines | unmarked | line break | 3311 | 6.4 | 3.7 / 5.4 |
| Latin, line-final letter written M | all | line break | 3311 | 2.8 | 3.8 / 5.5 |
| Latin, line-final letter written M | unmarked | line break | 1994 | 3.8 | 1.2 / 3.3 |
| Voynich A+B | all | line break | 3311 | -1.5 | 35.8 / 41.3 |
| Voynich A+B | unmarked | line break | 1302 | -1.2 | 16.9 / 20.6 |
| Voynich A+B | all | plant stem | 732 | 1.6 | 6.8 / 9.4 |
| Voynich A+B | unmarked | plant stem | 419 | 0.5 | 4.2 / 6.4 |
| Voynich A | all | line break | 1323 | -1.2 | 11.5 / 14.6 |
| Voynich A | unmarked | line break | 614 | 0.6 | 6.2 / 9.2 |
| Voynich A | all | plant stem | 518 | 0.9 | 4.3 / 6.3 |
| Voynich A | unmarked | plant stem | 289 | -0.5 | 1.5 / 3.8 |
| Voynich B | all | line break | 1988 | -0.7 | 36.6 / 42.4 |
| Voynich B | unmarked | line break | 688 | -1.1 | 17.5 / 20.3 |
| Voynich B | all | plant stem | 214 | 2.5 | 3.6 / 5.9 |
| Voynich B | unmarked | plant stem | 130 | 0.9 | 2.7 / 4.7 |

- Rule, fixed before the run: controls must show a plain Latin junction across breaks (z >= 3); with M planted, all pairs must fall below the matched in-line 5th percentile and the unmarked pairs must reach z >= 3 and that pair's own 5th percentile; else control-failed. Voynich A+B line breaks, unmarked pairs: undecided if matched in-line median z < 4; supported (the reset was the forms) if z >= 3 and >= the matched 5th percentile; refuted (the reset is the pen's) if z < 2; else undecided. Stems, A and B rows are descriptive.
- Verdict: refuted: the junction stops at line breaks even where neither side is a positional form; the reset is the pen's
