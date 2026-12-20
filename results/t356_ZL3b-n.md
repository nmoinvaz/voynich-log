## T356: same word straight below itself (voynich_20261028/data/ZL3b-n.txt)

Same whole word, lower word (not first in its line) vs the upper word covering its start; no-gap lines of one paragraph. Null: lower words permuted within (page, fifth of the line), 1000 permutations. Pages split at random into halves (seed 356).

| Pairs | n | Same word O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line above | 19984 | 0.52 | -10.5 | 0.49, -7.9 | 0.55, -7.2 |
| Line above, one word right | 18380 | 0.47 | -11.0 | 0.47, -8.2 | 0.48, -8.2 |
| Two lines above | 14419 | 0.59 | -7.3 | 0.56, -5.1 | 0.62, -5.0 |
| Other line of the page, not adjacent | 19926 | 0.38 | -13.7 | 0.41, -8.9 | 0.34, -10.1 |
| Latin Bible in the Voynich's lines, line above | 19984 | 0.44 | -11.3 | 0.47, -7.2 | 0.41, -8.4 |
| German Bible in the Voynich's lines, line above | 19984 | 0.62 | -8.3 | 0.65, -5.5 | 0.60, -6.3 |

- Rule, fixed before the run: supported if the line above gives O/E <= 0.75 and z <= -4 in both halves while two lines above, a non-adjacent line and both Bible texts give O/E >= 0.85; refuted if a non-adjacent line or a Bible text gives O/E <= 0.75; else undecided.
- Verdict: refuted: the avoidance shows up without writing contact or in ordinary text, so it comes from the measure or the vocabulary
