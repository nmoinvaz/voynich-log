## T434a: does the line break know the next word?

G = beta(second word of line k+1) - beta(first word of line k+1) in a within-page OLS of line k's length on both and on line k+1's length (EVA characters; Bible letters). Greedy filling of a fixed text gives G near +0.5. 95% CI from 1,000 page-cluster bootstraps.

### ZL: 2273 eligible line pairs

| Text | Break rule | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |
|---|---|---:|---|---:|---:|---:|
| Latin poured | greedy | 2270 | +0.519 (+0.394 to +0.649) | -0.481 | +0.038 | -0.96 |
| Latin poured | threshold | 2272 | +0.003 (-0.150 to +0.163) | +0.053 | +0.056 | -0.92 |
| Italian poured | greedy | 2253 | +0.475 (+0.364 to +0.585) | -0.421 | +0.054 | -0.98 |
| Italian poured | threshold | 2271 | +0.066 (-0.111 to +0.237) | -0.119 | -0.053 | -0.96 |
| German poured | greedy | 2262 | +0.503 (+0.364 to +0.626) | -0.497 | +0.006 | -0.95 |
| German poured | threshold | 2263 | -0.034 (-0.239 to +0.171) | -0.105 | -0.140 | -0.90 |
| Naibbe poured | greedy | 2271 | +0.585 (+0.367 to +0.820) | -0.641 | -0.057 | -1.00 |
| Naibbe poured | threshold | 2270 | -0.095 (-0.341 to +0.154) | +0.181 | +0.086 | -0.97 |
| Timm poured | greedy | 2272 | +0.547 (+0.369 to +0.732) | -0.565 | -0.017 | -1.01 |
| Timm poured | threshold | 2264 | +0.055 (-0.185 to +0.309) | +0.028 | +0.083 | -0.92 |

Controls (ZL): greedy CI lower > 0 in 5/5 (pass); threshold CI includes 0 in 5/5 (pass); G_ctrl +0.519, bar +0.259.

### IT2a: 2487 eligible line pairs

| Text | Break rule | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |
|---|---|---:|---|---:|---:|---:|
| Latin poured | greedy | 2483 | +0.585 (+0.476 to +0.698) | -0.563 | +0.022 | -0.99 |
| Latin poured | threshold | 2482 | +0.089 (-0.065 to +0.246) | -0.087 | +0.002 | -0.92 |
| Italian poured | greedy | 2475 | +0.562 (+0.445 to +0.679) | -0.532 | +0.030 | -0.93 |
| Italian poured | threshold | 2481 | +0.145 (+0.005 to +0.284) | -0.166 | -0.021 | -0.86 |
| German poured | greedy | 2474 | +0.362 (+0.203 to +0.521) | -0.358 | +0.004 | -0.98 |
| German poured | threshold | 2481 | +0.205 (+0.041 to +0.364) | -0.126 | +0.078 | -0.84 |
| Naibbe poured | greedy | 2483 | +0.369 (+0.156 to +0.581) | -0.429 | -0.060 | -0.95 |
| Naibbe poured | threshold | 2482 | +0.117 (-0.080 to +0.350) | +0.060 | +0.177 | -0.92 |
| Timm poured | greedy | 2486 | +0.640 (+0.431 to +0.845) | -0.629 | +0.011 | -1.01 |
| Timm poured | threshold | 2481 | -0.162 (-0.393 to +0.092) | +0.136 | -0.027 | -0.92 |

Controls (IT2a): greedy CI lower > 0 in 5/5 (pass); threshold CI includes 0 in 3/5 (FAIL); G_ctrl +0.562, bar +0.281.
