# T759 · Do line-final words pair with the line-final word above?

Issue #362. Plan: `plan.md`, committed with the script and fixture. Gate: `gate_*.json`, committed before any score. Tables: `t759.md`. Graph: `t759.svg`.

**Call: do not pair.** In ZL3b-n the seven pairs of T658 occur 225 times in 3,311 line pairs of last words, against 220.3 expected under a page exchange: O/E 1.02, interval 0.93 to 1.12, p .354. The gate passed (20/20 in both readings, 1 and 0 false positives of 20), p is above .05, and the interval's upper end is under 1.2. IT2a-n agrees: 222 against 208.1, O/E 1.07 (0.97 to 1.17), p .118.

Line ends do not carry the opening pairs, so the habit is not a vertical glance at any line edge. It fits the reading that the scribe looks to where the run above began.

## Beside the call (post hoc, not gated, not part of the rule)

| Units | ZL3b O/E (interval) | p | IT2a O/E (interval) | p |
|---|---|---|---|---|
| Last words, first glyphs (primary) | 1.02 (0.93 to 1.12) | .354 | 1.07 (0.97 to 1.17) | .118 |
| Last glyphs of the last words | 1.07 (0.85 to 1.29) | .309 | 1.06 (0.85 to 1.27) | .335 |
| Lines within one word in length | 1.17 (1.04 to 1.30) | .005 | 1.17 (1.03 to 1.31) | .007 |
| The rest | 0.83 (0.69 to 0.98) | .988 | 0.87 (0.71 to 1.04) | .951 |

* Where the two lines are within one word in length, the ends do pair (O/E 1.17 in both readings, intervals above 1). Where they are further apart the total falls below expectation. The primary pools both, which is why it sits at 1.02. These subsets are not gated and are one split chosen in the plan, so read them as a lead, not a result.
* Same-class pairs on first glyphs run below expectation: 670 against 742.2 in ZL3b (O/E 0.90), with the near-length subset at 0.84 and the rest at 1.00.
* In the last-glyph rows only y>o and y>d have nonzero expectation, because last glyphs are almost all y, n, r, l, m and other non-class glyphs. That row has little power and is descriptive.

"Last readable word" is the last word the loader keeps, as in T343's rows. The near split is word counts differing by at most one.

## Files

`plan.md`, `gate_ZL3b.json`, `gate_IT2a.json`, `score_*.json`, `t759.md`, `t759.svg`, `*.log`, `done.*.txt`, fixture and four mutation logs (`fixture_--mutate=*.log`, each fails as intended). Scripts: `scripts/t759_ends.py`, `t759_run.sh`, `t759_graph.py`.
