## T473 run summary (rows only; the README judges)

### Part 1 gate and diagnostics (Naibbe accuracy, median of 3 seeds)

| Arm | N | Median acc | Min-max |
|---|---|---:|---|
| falsemerge | all4 | 0.090 | 0.081-0.115 |
| falsemerge | kt | 0.159 | 0.157-0.195 |
| split | 4 | 0.091 | 0.072-0.097 |
| split-merge | 1 | 0.905 | 0.901-0.918 |
| split-merge | 4 | 0.917 | 0.914-0.918 |

### Part 2 gate and diagnostic (Naibbe)

| Arm | Overall acc | Shared-token acc | Standard solve overall | Standard solve shared-token | Units chosen |
|---|---:|---:|---:|---:|---|
| shared | 0.142 | 0.246 | 0.162 | 0.249 | [[118, 8], [200, 4], [207, 0], [189, 4]] |
| unshared | 0.911 | 0.000 | 0.913 | 0.000 | [[68, 17], [188, 7], [161, 2], [162, 8]] |
| shared-oracle | 0.126 | 0.218 | - | - | [[3, 4], [0, 18], [1, 17], [2, 11]] |

Part 2 gate: fail
- part 1 all4: solvable 13 of 16, best share {'A': (0.03454862793544368, 'Spanish'), 'B': (0.08409807894240261, 'Turkish')}, verdict refuted
- part 1 kt: solvable 9 of 16, best share {'A': (0.047272919473806, 'Hungarian'), 'B': (0.09169342741750419, 'Hungarian')}, verdict refuted
- part 1 lr: solvable 6 of 16, best share {'A': (0.0423983297450544, 'Turkish'), 'B': (0.06605830145177387, 'Turkish')}, verdict undecided
- part 1 chsh: solvable 9 of 16, best share {'A': (0.058979202221126986, 'French'), 'B': (0.08176730770304008, 'Hungarian')}, verdict refuted
- part 1 ao: solvable 9 of 16, best share {'A': (0.09148171567258821, 'Polish'), 'B': (0.07507631241815697, 'Hungarian')}, verdict refuted
