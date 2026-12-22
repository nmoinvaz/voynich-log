Types gate, 540 pairs

| scheme | removed, k <= 128 | removed, k <= 16 |
|---|---:|---:|
| word | 13 of 108 | 18 of 108 |
| letter | 11 of 108 | 103 of 108 |
| chunk 1-2 | 2 of 108 | 13 of 108 |
| chunk 2 | 12 of 108 | 15 of 108 |
| chunk 3 | 23 of 108 | 23 of 108 |
| all | 61 of 540 | 172 of 540 |

Untestable (under 10,000 units): 0
Smallest passing k for letters: 8: 2, 16: 3, 32: 1, 64: 4, 128: 87, none: 11

Exploratory: each planted language on its own

| language | qualifying triples | most true survivals with wrong <= 4 | least worst-wrong with true >= 16 (triple) |
|---|---:|---:|---|
| Latin | 0 | 6 | 15 (0.2, 0.2, 0.2) |
| Arabic | 0 | 14 | 8 (0.4, 0.15, 0.15) |
| Tagalog | 445 | 20 | 0 (0.3, 0.15, 0.15) |

Band ratios (planted: mean over 20 replicates, B part; sd / mean in brackets)

| text | lag 1 | lags 2-4 | lags 5-10 | types per 10k |
|---|---:|---:|---:|---:|
| Voynich A | 1.25 | 1.38 | 1.25 | 2894 |
| Voynich B | 1.24 | 1.47 | 1.24 | 2541 |
| planted Latin | 1.73 (0.13) | 4.40 (0.07) | 4.98 (0.06) | 1871 |
| planted Arabic | 2.37 (0.22) | 4.57 (0.08) | 5.37 (0.05) | 2988 |
| planted Tagalog | 3.97 (0.18) | 4.86 (0.05) | 4.46 (0.03) | 1414 |
