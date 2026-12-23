## T383b: marks by scribe within Currier B (voynich_20261028/data/ZL3b-n.txt)

Hands 2, 3, 5 (Davis, $H) on B pages: 46/28/7 pages; herbal B: 20/6/6. z of I(mark; hand | frame), mixed frames only, against 1000 permutations of page labels. O/E: marked slots over the frame-rate expectation per label.

| Text | Class | Labels | Pages | Slots | z | O/E per label |
|---|---|---|---:|---:|---:|---|
| control: planted_hand3_plume | plume | hands | 81 | 6578 | -0.6 | 2:0.99 3:1.00 5:1.01 |
| control: latin_random_u | u | hands | 81 | 7234 | -4.8 | 2:0.98 3:1.02 5:0.97 |
| Voynich B | plume | all | 81 | 6435 | 0.3 | 2:1.11 3:0.86 5:1.13 |
| Voynich B | plume | herbal | 32 | 940 | 0.4 | 2:0.95 3:1.13 5:1.06 |
| Voynich B | plume | drift_all | 46 | 3176 | -0.4 | early:0.92 late:1.04 |
| Voynich B | plume | drift_herbal | 20 | 629 | 0.6 | early:0.94 late:1.06 |
| Voynich B | loop | all | 81 | 8048 | -0.9 | 2:0.95 3:1.06 5:0.88 |
| Voynich B | loop | herbal | 32 | 1194 | 0.3 | 2:0.89 3:1.23 5:1.20 |
| Voynich B | loop | drift_all | 46 | 3846 | 3.0 | early:0.73 late:1.14 |
| Voynich B | loop | drift_herbal | 20 | 776 | 1.8 | early:0.96 late:1.04 |
| Voynich B | dloop | all | 81 | 469 | -0.8 | 2:1.12 3:0.85 5:1.48 |
| Voynich B | dloop | herbal | 32 | 83 | -0.8 | 2:0.91 3:1.09 5:1.33 |
| Voynich B | dloop | drift_all | 46 | 207 | -0.6 | early:1.01 late:0.99 |
| Voynich B | dloop | drift_herbal | 20 | 58 | 0.2 | early:1.05 late:0.96 |
| Voynich B | bloop | all | 81 | 685 | -0.3 | 2:1.00 3:0.97 5:1.19 |
| Voynich B | bloop | herbal | 32 | 130 | -1.0 | 2:0.94 3:2.02 5:0.82 |
| Voynich B | bloop | drift_all | 46 | 391 | 1.3 | early:0.77 late:1.15 |
| Voynich B | bloop | drift_herbal | 20 | 94 | -0.7 | early:1.04 late:0.95 |
| Voynich B | bench | all | 81 | 3405 | 1.3 | 2:0.98 3:1.07 5:0.71 |
| Voynich B | bench | herbal | 32 | 531 | -0.3 | 2:1.05 3:0.81 5:0.94 |
| Voynich B | bench | drift_all | 46 | 1876 | 0.5 | early:0.95 late:1.04 |
| Voynich B | bench | drift_herbal | 20 | 355 | 1.7 | early:1.17 late:0.88 |

- Controls pass: False (planted hand-3 plume z >= 5; random Latin u/V z < 5).
- Rule, fixed before the run: a class is marked by scribe habit if z >= 5 on all B pages and z >= 3 on herbal B pages, in both transcriptions, while the drift split of hand 2's pages (all, herbal) stays under 5. If the drift split also reaches 5, the class is undecided (book order alone does it). Cross-transcription verdict in t383b.md.
