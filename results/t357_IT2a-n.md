## T357: line-to-line tests rerun without self-matches (voynich_20261028/data/IT2a-n.txt)

Null permutes the lower word within (stratum, class); within a class no line is both upper and lower, so no word can be compared with itself. 1000 permutations. Halves as in each original test (seeds 348, 355, 356).

### First glyph (T343, T348, T355)

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line openings | 3277 | 0.54 | -11.3 | 0.52, -8.1 | 0.56, -7.7 |
| Post-gap openings | 465 | 0.86 | -2.0 | 0.79, -1.8 | 0.91, -0.9 |
| Word straight above (page null) | 19328 | 1.14 | 9.5 | 1.15, 7.2 | 1.14, 6.4 |
| Same word index | 18077 | 1.11 | 6.6 | 1.14, 6.5 | 1.07, 3.1 |
| Half a line to the right | 19328 | 1.04 | 2.3 | 1.01, 0.4 | 1.06, 2.9 |
| d = -2 (page and fifth-of-line null) | 15355 | 1.02 | 1.3 | 1.04, 1.6 | 1.01, 0.3 |
| d = -1 (page and fifth-of-line null) | 18135 | 1.04 | 2.5 | 1.04, 2.0 | 1.04, 1.9 |
| d = +0 (page and fifth-of-line null) | 19328 | 1.10 | 7.5 | 1.11, 5.1 | 1.11, 5.0 |
| d = +1 (page and fifth-of-line null) | 17860 | 1.03 | 2.2 | 1.04, 1.8 | 1.03, 1.3 |
| d = +2 (page and fifth-of-line null) | 15857 | 1.08 | 5.3 | 1.07, 3.1 | 1.10, 4.5 |

- First-glyph link (MI z), T343: line openings 22.47, post-gap openings -0.05.

### Same whole word (T356)

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line above | 19328 | 1.37 | 5.3 | 1.38, 3.5 | 1.37, 3.8 |
| Line above, one word right | 17860 | 1.29 | 4.1 | 1.25, 2.4 | 1.36, 3.6 |
| Two lines above | 13956 | 1.30 | 3.6 | 1.32, 2.6 | 1.27, 2.5 |
| Other line of the page, not adjacent | 19256 | 1.11 | 1.6 | 1.17, 1.6 | 1.07, 0.7 |
| Latin Bible in the Voynich's lines | 19328 | 1.14 | 1.9 | 1.17, 1.6 | 1.13, 1.1 |
| German Bible in the Voynich's lines | 19328 | 1.33 | 4.9 | 1.35, 3.7 | 1.31, 3.2 |

- Rule, fixed before the run: each earlier verdict stands if its own rule, applied to these numbers, gives the same verdict; otherwise it is corrected by a new finding.
- T348 rule: control-failed. T355 rule: supported. T356 rule: undecided.
