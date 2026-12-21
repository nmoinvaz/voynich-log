# T385c': B one-offs as code names, against rare words (post hoc, exploratory)

Controls replaced after T385c failed; rule posted in nmoinvaz/voynich-log#29 before this run. Mid-line B tokens of types used once (hapax) or 2-4 times (rare), scored as T337 E1. Delta per class as in T385c; D = Delta(hapax) - Delta(rare). Null: class labels permuted within page, 1000 times.

A smoke run on the Voynich (10 permutations, D +0.96, p .27) was seen before this run. The rule had been posted and was not changed.

| Transcription | Text | Hapax / rare tokens | Delta hapax | Delta rare | D | p (D > 0) | Outcome |
|---|---|---|---:|---:|---:|---:|---|
| ZL | Control: 232 nulls at random gaps, all pages | 2170 / 1748 | +0.69 | -0.03 | +0.72 | 0.0879 | not name-like |
| ZL | Control: 232 names on 16 pages (20%) | 2201 / 1735 | +1.17 | +0.00 | +1.17 | 0.0330 | undecided |
| ZL | Voynich B | 2020 / 1712 | +1.04 | +0.05 | +0.99 | 0.0400 | undecided |
| IT2a | Control: 230 nulls at random gaps, all pages | 2210 / 1788 | +1.12 | -0.14 | +1.26 | 0.0280 | undecided |
| IT2a | Control: 230 names on 16 pages (20%) | 2227 / 1793 | +1.51 | -0.00 | +1.51 | 0.0270 | undecided |
| IT2a | Voynich B | 2059 / 1759 | +1.52 | -0.03 | +1.55 | 0.0130 | undecided |

- Rule: name-like if D > 0 with p < .01; not name-like if p >= .05; else undecided. Controls: names planted on 20% of pages must be name-like; nulls at random gaps must not.
- Controls: ZL: FAIL; IT2a: FAIL
- Verdict (exploratory): control-failed (ZL: undecided; IT2a: undecided)
