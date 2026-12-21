## T434b: is a line's last word chosen to fill the room left?

F = -beta(start position of the last word) in a within-page OLS of the last word's length on its start and on the mean length of the neighboring full lines. Threshold breaking gives F near 0; fitting the last word to the room gives F well above greedy. G is T434a's lookahead statistic on the same pour. 95% CIs from 1,000 page-cluster bootstraps.

### ZL: 2323 lines with a full neighbor

| Text | Break rule | Lines | F (95% CI) | Line-final shortening | G (T434a) |
|---|---|---:|---|---:|---|
| Latin poured | greedy | 2307 | +0.177 (+0.154 to +0.202) | -0.2% | +0.513 (+0.376 to +0.647) |
| Latin poured | threshold | 2309 | +0.061 (+0.042 to +0.080) | +22.6% | +0.092 (-0.083 to +0.278) |
| Latin poured | fit | 2317 | +0.209 (+0.176 to +0.240) | -6.7% | +0.032 (-0.102 to +0.164) |
| Italian poured | greedy | 2294 | +0.196 (+0.176 to +0.216) | -1.3% | +0.484 (+0.364 to +0.595) |
| Italian poured | threshold | 2304 | +0.092 (+0.072 to +0.114) | +28.5% | +0.030 (-0.106 to +0.168) |
| Italian poured | fit | 2319 | +0.235 (+0.207 to +0.266) | -9.4% | +0.092 (-0.011 to +0.199) |
| German poured | greedy | 2303 | +0.134 (+0.112 to +0.160) | +0.3% | +0.540 (+0.398 to +0.693) |
| German poured | threshold | 2309 | +0.061 (+0.042 to +0.080) | +17.7% | -0.176 (-0.353 to -0.009) |
| German poured | fit | 2318 | +0.195 (+0.157 to +0.234) | -2.1% | +0.175 (-0.003 to +0.352) |
| Naibbe poured | greedy | 2314 | +0.088 (+0.072 to +0.105) | +0.2% | +0.603 (+0.405 to +0.812) |
| Naibbe poured | threshold | 2314 | +0.022 (+0.012 to +0.032) | +10.1% | +0.187 (-0.104 to +0.472) |
| Naibbe poured | fit | 2321 | +0.118 (+0.100 to +0.138) | -5.6% | +0.199 (-0.041 to +0.416) |
| Timm poured | greedy | 2316 | +0.099 (+0.081 to +0.118) | +1.2% | +0.503 (+0.314 to +0.684) |
| Timm poured | threshold | 2313 | +0.034 (+0.023 to +0.045) | +11.2% | +0.021 (-0.248 to +0.272) |
| Timm poured | fit | 2317 | +0.119 (+0.095 to +0.143) | -6.2% | +0.237 (+0.035 to +0.443) |

Controls (ZL, Naibbe and Timm): fit CI lower bounds +0.100, +0.095 vs threshold CI upper bounds +0.032, +0.045: pass. Mean F: greedy +0.093, threshold +0.028, fit +0.119; bar M +0.073.

### IT2a: 2465 lines with a full neighbor

| Text | Break rule | Lines | F (95% CI) | Line-final shortening | G (T434a) |
|---|---|---:|---|---:|---|
| Latin poured | greedy | 2450 | +0.196 (+0.171 to +0.223) | +1.3% | +0.487 (+0.351 to +0.609) |
| Latin poured | threshold | 2451 | +0.074 (+0.053 to +0.097) | +22.6% | +0.010 (-0.140 to +0.147) |
| Latin poured | fit | 2460 | +0.208 (+0.169 to +0.252) | -5.7% | +0.173 (+0.048 to +0.310) |
| Italian poured | greedy | 2446 | +0.183 (+0.159 to +0.208) | -1.8% | +0.432 (+0.313 to +0.554) |
| Italian poured | threshold | 2443 | +0.088 (+0.064 to +0.114) | +26.4% | -0.011 (-0.136 to +0.122) |
| Italian poured | fit | 2461 | +0.226 (+0.188 to +0.268) | -9.3% | +0.112 (-0.004 to +0.232) |
| German poured | greedy | 2441 | +0.137 (+0.113 to +0.162) | -0.3% | +0.440 (+0.310 to +0.582) |
| German poured | threshold | 2447 | +0.069 (+0.052 to +0.088) | +20.4% | -0.151 (-0.329 to +0.050) |
| German poured | fit | 2462 | +0.164 (+0.128 to +0.203) | -3.6% | +0.107 (-0.027 to +0.230) |
| Naibbe poured | greedy | 2454 | +0.079 (+0.064 to +0.098) | +0.3% | +0.469 (+0.277 to +0.661) |
| Naibbe poured | threshold | 2453 | +0.021 (+0.013 to +0.031) | +9.0% | -0.160 (-0.384 to +0.063) |
| Naibbe poured | fit | 2458 | +0.113 (+0.093 to +0.137) | -8.1% | +0.272 (+0.043 to +0.514) |
| Timm poured | greedy | 2454 | +0.088 (+0.073 to +0.105) | +1.9% | +0.614 (+0.411 to +0.809) |
| Timm poured | threshold | 2451 | +0.032 (+0.022 to +0.042) | +10.8% | +0.001 (-0.264 to +0.269) |
| Timm poured | fit | 2464 | +0.117 (+0.098 to +0.142) | -5.3% | +0.088 (-0.101 to +0.261) |

Controls (IT2a, Naibbe and Timm): fit CI lower bounds +0.093, +0.098 vs threshold CI upper bounds +0.031, +0.042: pass. Mean F: greedy +0.084, threshold +0.027, fit +0.115; bar M +0.071.
