## T434a: does the line break know the next word?

G = beta(second word of line k+1) - beta(first word of line k+1) in a within-page OLS of line k's length on both, on line k+1's length and on line k's last word (EVA characters; Bible letters). Greedy filling of a fixed text gives G near +0.5. 95% CI from 1,000 page-cluster bootstraps.

### ZL: 2273 eligible line pairs

| Text | Break rule | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |
|---|---|---:|---|---:|---:|---:|
| Latin poured | greedy | 2270 | +0.522 (+0.397 to +0.645) | -0.485 | +0.037 | -0.96 |
| Latin poured | threshold | 2272 | -0.031 (-0.176 to +0.124) | +0.090 | +0.060 | -0.92 |
| Italian poured | greedy | 2253 | +0.473 (+0.360 to +0.587) | -0.418 | +0.055 | -0.98 |
| Italian poured | threshold | 2271 | -0.051 (-0.223 to +0.114) | +0.012 | -0.039 | -0.96 |
| German poured | greedy | 2262 | +0.503 (+0.360 to +0.626) | -0.496 | +0.006 | -0.95 |
| German poured | threshold | 2263 | -0.056 (-0.272 to +0.157) | -0.056 | -0.112 | -0.90 |
| Naibbe poured | greedy | 2271 | +0.583 (+0.367 to +0.822) | -0.639 | -0.056 | -1.00 |
| Naibbe poured | threshold | 2270 | -0.119 (-0.353 to +0.128) | +0.192 | +0.073 | -0.97 |
| Timm poured | greedy | 2272 | +0.543 (+0.365 to +0.729) | -0.563 | -0.019 | -1.01 |
| Timm poured | threshold | 2264 | +0.011 (-0.212 to +0.256) | +0.041 | +0.053 | -0.92 |

Controls (ZL): greedy CI lower > 0 in 5/5 (pass); threshold CI includes 0 in 5/5 (pass); G_ctrl +0.522, bar +0.261.

### IT2a: 2487 eligible line pairs

| Text | Break rule | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |
|---|---|---:|---|---:|---:|---:|
| Latin poured | greedy | 2483 | +0.582 (+0.476 to +0.693) | -0.561 | +0.021 | -0.99 |
| Latin poured | threshold | 2482 | +0.065 (-0.086 to +0.223) | -0.041 | +0.024 | -0.92 |
| Italian poured | greedy | 2475 | +0.556 (+0.432 to +0.680) | -0.527 | +0.029 | -0.93 |
| Italian poured | threshold | 2481 | +0.071 (-0.068 to +0.213) | -0.062 | +0.009 | -0.86 |
| German poured | greedy | 2474 | +0.359 (+0.201 to +0.519) | -0.353 | +0.006 | -0.98 |
| German poured | threshold | 2481 | +0.179 (+0.009 to +0.343) | -0.076 | +0.103 | -0.84 |
| Naibbe poured | greedy | 2483 | +0.363 (+0.150 to +0.574) | -0.420 | -0.057 | -0.95 |
| Naibbe poured | threshold | 2482 | +0.107 (-0.091 to +0.342) | +0.058 | +0.165 | -0.92 |
| Timm poured | greedy | 2486 | +0.638 (+0.425 to +0.844) | -0.627 | +0.011 | -1.01 |
| Timm poured | threshold | 2481 | -0.159 (-0.390 to +0.086) | +0.127 | -0.033 | -0.92 |

Controls (IT2a): greedy CI lower > 0 in 5/5 (pass); threshold CI includes 0 in 4/5 (pass); G_ctrl +0.556, bar +0.278.
