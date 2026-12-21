## T383b: marks by scribe within Currier B (voynich_20261028/data/IT2a-n.txt)

Hands 2, 3, 5 (Davis, $H) on B pages: 46/28/7 pages; herbal B: 20/6/6. z of I(mark; hand | frame), mixed frames only, against 1000 permutations of page labels. O/E: marked slots over the frame-rate expectation per label.

| Text | Class | Labels | Pages | Slots | z | O/E per label |
|---|---|---|---:|---:|---:|---|
| control: planted_hand3_plume | plume | hands | 81 | 6611 | -1.4 | 2:1.00 3:1.00 5:0.98 |
| control: latin_random_u | u | hands | 81 | 7219 | -5.2 | 2:0.99 3:1.01 5:1.01 |
| Voynich B | plume | all | 81 | 6436 | 0.0 | 2:1.11 3:0.87 5:1.10 |
| Voynich B | plume | herbal | 32 | 930 | 0.5 | 2:0.97 3:1.13 5:0.99 |
| Voynich B | plume | drift_all | 46 | 3194 | -0.7 | early:0.91 late:1.04 |
| Voynich B | plume | drift_herbal | 20 | 617 | 0.7 | early:0.96 late:1.04 |
| Voynich B | loop | all | 81 | 8040 | -0.7 | 2:0.95 3:1.06 5:0.87 |
| Voynich B | loop | herbal | 32 | 1202 | 0.9 | 2:0.88 3:1.26 5:1.19 |
| Voynich B | loop | drift_all | 46 | 3841 | 3.4 | early:0.73 late:1.14 |
| Voynich B | loop | drift_herbal | 20 | 771 | 2.7 | early:0.96 late:1.03 |
| Voynich B | dloop | all | 81 | 478 | -1.0 | 2:1.11 3:0.85 5:1.73 |
| Voynich B | dloop | herbal | 32 | 79 | -0.6 | 2:0.92 3:1.14 5:1.35 |
| Voynich B | dloop | drift_all | 46 | 216 | -0.1 | early:0.97 late:1.02 |
| Voynich B | dloop | drift_herbal | 20 | 54 | 0.1 | early:1.00 late:1.00 |
| Voynich B | bloop | all | 81 | 696 | -0.3 | 2:1.00 3:0.99 5:1.08 |
| Voynich B | bloop | herbal | 32 | 137 | -0.3 | 2:0.93 3:2.31 5:0.71 |
| Voynich B | bloop | drift_all | 46 | 393 | 1.6 | early:0.77 late:1.15 |
| Voynich B | bloop | drift_herbal | 20 | 95 | -0.1 | early:1.07 late:0.92 |
| Voynich B | bench | all | 81 | 3457 | 0.9 | 2:0.99 3:1.05 5:0.79 |
| Voynich B | bench | herbal | 32 | 551 | 0.6 | 2:1.03 3:0.80 5:1.06 |
| Voynich B | bench | drift_all | 46 | 1903 | 0.1 | early:0.93 late:1.05 |
| Voynich B | bench | drift_herbal | 20 | 364 | 2.1 | early:1.12 late:0.91 |

- Controls pass: False (planted hand-3 plume z >= 5; random Latin u/V z < 5).
- Rule, fixed before the run: a class is marked by scribe habit if z >= 5 on all B pages and z >= 3 on herbal B pages, in both transcriptions, while the drift split of hand 2's pages (all, herbal) stays under 5. If the drift split also reaches 5, the class is undecided (book order alone does it). Cross-transcription verdict in t383b.md.
