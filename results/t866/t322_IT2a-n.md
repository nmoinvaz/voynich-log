## T322: does the opening rule need stacked lines? (voynich_20261028/data/IT2a-n.txt)

Consecutive lines of one paragraph; same first glyph as the line above. Expected count: the mean of a null that permutes the lower opening within (page, class) over all pairs, so no opening meets itself. Reference: 5000 random subsets of stacked pairs of the displaced size.

| Pairs | n | Same first glyph | Expected | O/E |
|---|---:|---:|---:|---:|
| Stacked (both lines P0) | 3174 | 216 | 413.1 | 0.52 |
| Displaced (lower line P1) | 66 | 8 | 14.1 | 0.57 |
| All pairs | 3343 | 239 | 442.7 | 0.54 |

Stacked subsets of 66 pairs: O/E 5th pct 0.16, median 0.51, 95th pct 0.92.

- Rule, fixed before the run: supported if the displaced O/E is at or above the 95th percentile of the stacked subsets; refuted if at or below their median; else undecided.
- Verdict: undecided
