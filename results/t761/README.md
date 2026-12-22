# T761 · Does the line-end tie fall as the two ends move apart?

Issue #364 (exploratory). Plan: `plan.md`, committed with the script and fixture. Gate: `gate_*.json`, committed before any binned total. Tables: `t761.md`. Graph: `t761.svg`.

**Call: mixed.** The gate failed: a tie of 1.37 planted in the nearest bin was caught by the trend test in 6 of 20 copies in ZL3b and 2 of 20 in IT2a, against the 16 needed. The measured trend is negative but not significant: Spearman -0.50 in both readings (ZL3b p .205, IT2a p .211). With five bins, p < .05 needs rho of -0.8 or lower, which a plant in one bin cannot produce.

## Per bin (first glyphs, glyph-count difference, primary)

| Bin | ZL3b O/E (interval) | p | IT2a O/E (interval) | p |
|---|---|---|---|---|
| 0 to 2 | 1.08 (0.94 to 1.24) | .148 | 1.09 (0.93 to 1.25) | .137 |
| 3 to 5 | 1.18 (1.02 to 1.35) | .036 | 1.15 (0.96 to 1.33) | .062 |
| 6 to 9 | 0.85 (0.62 to 1.12) | .879 | 1.02 (0.73 to 1.34) | .491 |
| 10 to 14 | 0.92 (0.51 to 1.33) | .756 | 1.12 (0.75 to 1.53) | .394 |
| 15 or more | 0.99 (0.77 to 1.24) | .570 | 1.00 (0.78 to 1.21) | .540 |

* The tie sits above 1 only in the two nearest bins (up to 5 glyphs apart) and is at or below 1 from 6 glyphs out. The first bin is not the highest, so the fall is a step, not a slope. The bins are small beyond 9 glyphs (E 7 to 34), and those intervals are wide.
* The nearest-bin plant is weak by design: one bin of five. A post hoc graded plant (1.37, 1.28, 1.19, 1.10 in the first four bins) was caught in 8 of 20 (ZL3b) and 7 of 20 (IT2a), also under 16. This test, with five bins and this many expected hits, cannot confirm a steady fall of that size.

## Beside the call (post hoc, not gated)

| Variant | ZL3b Spearman (p negative) | IT2a Spearman (p negative) | Note |
|---|---|---|---|
| Word-count difference, first glyphs | -0.70 (.119) | -0.70 (.125) | 0 words apart 1.17 and 1.20, 1 apart 1.07 and 1.06, 2 or more apart 0.78 to 0.91 |
| Glyph-count difference, last glyphs | +0.80 (.947) | +0.50 (.821) | E is 1 to 23 per bin; the 6 to 9 bin is 1.82 and 1.62 |

* Counting words instead of glyphs gives a steeper fall, with the 0-word bin the highest. A step at equal word count alone would point to a counting artifact; here the glyph bins also show the near-versus-far step, so both are consistent with it.
* The last-glyph rows only have y>o and y>d, with E of 1 to 23 per bin. Their positive trend is on counts of 2 to 10.

## Files

`plan.md`, `gate_*.json` and `graded_*.json`, `score_<reading>_<glyph|word|last>.json`, `t761.md`, `t761.svg`, `verdict.json`, `*.log`, `done.*.txt`, fixture and four mutation logs (`fixture_--mutate=*.log`, each fails as intended). Scripts: `scripts/t761_trend.py`, `t761_run.sh`, `t761_graph.py`.
