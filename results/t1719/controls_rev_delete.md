# T1719 controls (convention: rev_delete)

## Machinery against brute-force enumeration

| Toy lines | Distinct middle arrangements | DP equals enumeration |
|---|---|---|
| 11 | 560 | yes |
| 10 | 35 | yes |
| 8 | 30 | yes |
| 7 | 12 | yes |
| 5 | 2 | yes |
| 4 | 1 | yes |
| 3 | 1 | yes |

Conditional sampler: 400 of 400 draws hit the requested key with fixed lines and inventory intact.

## Judged (20 trials)

| Reading | Mean-F | Goal | Maximum | Target | Ordered | Neighbors | Unplanted | Missed targets | Exact-power | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b | 36.356 | 73 | 79 | 73 | 20 | 0 | 0 | 0 | 100.0000% | pass |
| IT2a | 35.753 | 72 | 77 | 72 | 20 | 0 | 0 | 0 | 100.0000% | pass |

## Supplementary (400 trials)

| Reading | Mean-F | Goal | Maximum | Target | Ordered | Neighbors | Unplanted | Missed targets | Exact-power | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b | 36.356 | 73 | 79 | 73 | 400 | 3 | 0 | 0 | 100.0000% | pass |
| IT2a | 35.753 | 72 | 77 | 72 | 400 | 3 | 2 | 0 | 100.0000% | pass |

Gates per trial count: ordered >= 90%, neighbors <= 5%, unplanted <= 5%, every plant on target.
Machinery: pass.
