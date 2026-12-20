## T356: same word straight below itself (voynich_20261028/data/IT2a-n.txt)

Same whole word, lower word (not first in its line) vs the upper word covering its start; no-gap lines of one paragraph. Null: lower words permuted within (page, fifth of the line), 1000 permutations. Pages split at random into halves (seed 356).

| Pairs | n | Same word O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line above | 19328 | 0.51 | -11.1 | 0.49, -7.7 | 0.53, -7.6 |
| Line above, one word right | 17860 | 0.49 | -11.0 | 0.47, -8.0 | 0.52, -7.5 |
| Two lines above | 13956 | 0.61 | -7.0 | 0.56, -5.2 | 0.66, -4.3 |
| Other line of the page, not adjacent | 19279 | 0.35 | -13.3 | 0.38, -9.2 | 0.32, -10.5 |
| Latin Bible in the Voynich's lines, line above | 19328 | 0.43 | -11.1 | 0.47, -7.7 | 0.38, -8.4 |
| German Bible in the Voynich's lines, line above | 19328 | 0.60 | -9.2 | 0.65, -5.4 | 0.56, -6.9 |

- Rule, fixed before the run: supported if the line above gives O/E <= 0.75 and z <= -4 in both halves while two lines above, a non-adjacent line and both Bible texts give O/E >= 0.85; refuted if a non-adjacent line or a Bible text gives O/E <= 0.75; else undecided.
- Verdict: refuted: the avoidance shows up without writing contact or in ordinary text, so it comes from the measure or the vocabulary
