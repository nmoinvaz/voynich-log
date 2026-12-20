## T357: line-to-line tests rerun without self-matches (voynich_20261028/data/ZL3b-n.txt)

Null permutes the lower word within (stratum, class); within a class no line is both upper and lower, so no word can be compared with itself. 1000 permutations. Halves as in each original test (seeds 348, 355, 356).

### First glyph (T343, T348, T355)

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line openings | 3311 | 0.56 | -11.3 | 0.53, -8.2 | 0.59, -7.6 |
| Post-gap openings | 452 | 0.88 | -1.6 | 0.78, -1.9 | 0.97, -0.3 |
| Word straight above (page null) | 19984 | 1.13 | 8.9 | 1.16, 7.6 | 1.10, 4.8 |
| Same word index | 18500 | 1.09 | 5.6 | 1.12, 5.5 | 1.06, 2.7 |
| Half a line to the right | 19984 | 1.04 | 2.8 | 1.03, 1.3 | 1.06, 2.8 |
| d = -2 (page and fifth-of-line null) | 15917 | 1.01 | 0.9 | 1.03, 1.3 | 1.00, -0.1 |
| d = -1 (page and fifth-of-line null) | 18732 | 1.04 | 2.5 | 1.03, 1.4 | 1.05, 2.2 |
| d = +0 (page and fifth-of-line null) | 19984 | 1.10 | 6.9 | 1.10, 5.2 | 1.09, 4.7 |
| d = +1 (page and fifth-of-line null) | 18380 | 1.04 | 2.6 | 1.04, 1.8 | 1.04, 1.8 |
| d = +2 (page and fifth-of-line null) | 16419 | 1.07 | 4.9 | 1.08, 3.6 | 1.08, 3.5 |

- First-glyph link (MI z), T343: line openings 20.60, post-gap openings 1.80.

### Same whole word (T356)

| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |
|---|---:|---:|---:|---|---|
| Line above | 19984 | 1.44 | 6.6 | 1.39, 3.7 | 1.49, 4.9 |
| Line above, one word right | 18380 | 1.22 | 3.1 | 1.22, 2.1 | 1.23, 2.3 |
| Two lines above | 14419 | 1.28 | 3.4 | 1.29, 2.3 | 1.27, 2.4 |
| Other line of the page, not adjacent | 19902 | 0.99 | -0.2 | 1.13, 1.4 | 0.85, -1.5 |
| Latin Bible in the Voynich's lines | 19984 | 1.19 | 2.5 | 1.25, 2.2 | 1.12, 1.2 |
| German Bible in the Voynich's lines | 19984 | 1.27 | 4.3 | 1.30, 3.6 | 1.24, 2.8 |

- Rule, fixed before the run: each earlier verdict stands if its own rule, applied to these numbers, gives the same verdict; otherwise it is corrected by a new finding.
- T348 rule: control-failed. T355 rule: supported. T356 rule: undecided.
