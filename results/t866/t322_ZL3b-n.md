## T322: does the opening rule need stacked lines? (voynich_20261028/data/ZL3b-n.txt)

Consecutive lines of one paragraph; same first glyph as the line above. Expected count: the mean of a null that permutes the lower opening within (page, class) over all pairs, so no opening meets itself. Reference: 5000 random subsets of stacked pairs of the displaced size.

| Pairs | n | Same first glyph | Expected | O/E |
|---|---:|---:|---:|---:|
| Stacked (both lines P0) | 3184 | 227 | 415.1 | 0.55 |
| Displaced (lower line P1) | 65 | 7 | 12.8 | 0.55 |
| All pairs | 3378 | 250 | 446.6 | 0.56 |

Stacked subsets of 65 pairs: O/E 5th pct 0.20, median 0.54, 95th pct 0.96.

- Rule, fixed before the run: supported if the displaced O/E is at or above the 95th percentile of the stacked subsets; refuted if at or below their median; else undecided.
- Verdict: undecided
