## T439d: is the word before a drawing gap sized to the room before it?

F = -beta(start position of the left segment's last word) in a within-page OLS of its length on its start and on the mean left-segment width of the neighboring lines (T434b's statistic on the words before a drawing gap). 95% CIs from 1,000 page-cluster bootstraps.

### ZL: 525 left segments with a neighbor, on 83 pages

| Text | Break rule | Segments | F (95% CI) |
|---|---|---:|---|
| own words poured | greedy | 487 | +0.105 (+0.068 to +0.149) |
| own words poured | threshold | 493 | +0.025 (-0.000 to +0.052) |
| own words poured | fit | 500 | +0.157 (+0.124 to +0.193) |
| Naibbe poured | greedy | 488 | +0.070 (+0.039 to +0.107) |
| Naibbe poured | threshold | 486 | +0.009 (-0.018 to +0.038) |
| Naibbe poured | fit | 507 | +0.116 (+0.081 to +0.155) |
| Timm poured | greedy | 490 | +0.087 (+0.053 to +0.122) |
| Timm poured | threshold | 493 | +0.048 (+0.019 to +0.079) |
| Timm poured | fit | 507 | +0.112 (+0.082 to +0.152) |

Controls (ZL): fit CI lower bounds +0.124, +0.081, +0.082 vs threshold CI upper bounds +0.052, +0.038, +0.079: pass. Mean F: greedy +0.087, threshold +0.027, fit +0.129; bar M +0.078.

### IT2a: 569 left segments with a neighbor, on 89 pages

| Text | Break rule | Segments | F (95% CI) |
|---|---|---:|---|
| own words poured | greedy | 531 | +0.079 (+0.041 to +0.125) |
| own words poured | threshold | 531 | +0.024 (+0.001 to +0.053) |
| own words poured | fit | 544 | +0.099 (+0.065 to +0.153) |
| Naibbe poured | greedy | 533 | +0.036 (+0.013 to +0.075) |
| Naibbe poured | threshold | 532 | +0.027 (+0.008 to +0.051) |
| Naibbe poured | fit | 544 | +0.084 (+0.050 to +0.127) |
| Timm poured | greedy | 527 | +0.056 (+0.033 to +0.092) |
| Timm poured | threshold | 529 | +0.003 (-0.019 to +0.027) |
| Timm poured | fit | 542 | +0.091 (+0.047 to +0.143) |

Controls (IT2a): fit CI lower bounds +0.065, +0.050, +0.047 vs threshold CI upper bounds +0.053, +0.051, +0.027: FAIL. Mean F: greedy +0.057, threshold +0.018, fit +0.091; bar M +0.055.
