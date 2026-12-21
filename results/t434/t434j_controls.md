## T434j: does the scribe size the last two words of a line to the room, or only the last?

P = -slope of the second-to-last word's length on where it starts (within page, neighbors' width held); F = the same for the last word (T434b). 95% CIs from 1,000 page-cluster bootstraps.

### ZL: 2323 lines

| Stream | Rule | Noise u | Lines | P, second-to-last (95% CI) | F, last (95% CI) |
|---|---|---:|---:|---|---|
| own words | greedy | 0 | 2298 | +0.127 (+0.111 to +0.143) | +0.141 (+0.117 to +0.167) |
| own words | greedy | 1 | 2317 | +0.098 (+0.081 to +0.116) | +0.113 (+0.098 to +0.128) |
| own words | threshold | 0 | 2300 | +0.080 (+0.067 to +0.094) | +0.046 (+0.033 to +0.060) |
| own words | threshold | 1 | 2314 | +0.073 (+0.062 to +0.085) | +0.037 (+0.025 to +0.049) |
| own words | fit | 0 | 2315 | +0.129 (+0.107 to +0.153) | +0.191 (+0.155 to +0.227) |
| own words | fit | 1 | 2321 | +0.120 (+0.100 to +0.141) | +0.156 (+0.130 to +0.186) |
| own words | fit K=20 | 0 | 2314 | +0.152 (+0.128 to +0.179) | +0.221 (+0.186 to +0.258) |
| own words | fit K=20 | 1 | 2322 | +0.106 (+0.088 to +0.127) | +0.181 (+0.160 to +0.202) |
| own words | two-word planner | 0 | 2321 | +0.188 (+0.157 to +0.223) | +0.058 (+0.041 to +0.077) |
| Naibbe | greedy | 0 | 2304 | +0.103 (+0.087 to +0.122) | +0.105 (+0.084 to +0.127) |
| Naibbe | greedy | 1 | 2318 | +0.066 (+0.050 to +0.080) | +0.086 (+0.068 to +0.104) |
| Naibbe | threshold | 0 | 2297 | +0.060 (+0.048 to +0.074) | +0.024 (+0.014 to +0.034) |
| Naibbe | threshold | 1 | 2316 | +0.057 (+0.045 to +0.070) | +0.026 (+0.016 to +0.036) |
| Naibbe | fit | 0 | 2315 | +0.104 (+0.086 to +0.124) | +0.163 (+0.141 to +0.189) |
| Naibbe | fit | 1 | 2322 | +0.093 (+0.078 to +0.108) | +0.117 (+0.095 to +0.141) |
| Naibbe | fit K=20 | 0 | 2315 | +0.116 (+0.097 to +0.138) | +0.167 (+0.139 to +0.199) |
| Naibbe | fit K=20 | 1 | 2322 | +0.092 (+0.074 to +0.110) | +0.121 (+0.099 to +0.146) |
| Naibbe | two-word planner | 0 | 2322 | +0.176 (+0.143 to +0.213) | +0.026 (+0.010 to +0.045) |
| Timm | greedy | 0 | 2303 | +0.107 (+0.089 to +0.127) | +0.114 (+0.096 to +0.134) |
| Timm | greedy | 1 | 2319 | +0.081 (+0.068 to +0.096) | +0.096 (+0.076 to +0.116) |
| Timm | threshold | 0 | 2297 | +0.073 (+0.060 to +0.086) | +0.032 (+0.021 to +0.045) |
| Timm | threshold | 1 | 2314 | +0.062 (+0.052 to +0.071) | +0.038 (+0.027 to +0.050) |
| Timm | fit | 0 | 2316 | +0.117 (+0.097 to +0.136) | +0.150 (+0.126 to +0.175) |
| Timm | fit | 1 | 2318 | +0.098 (+0.081 to +0.115) | +0.126 (+0.108 to +0.146) |
| Timm | fit K=20 | 0 | 2317 | +0.124 (+0.100 to +0.149) | +0.152 (+0.123 to +0.183) |
| Timm | fit K=20 | 1 | 2320 | +0.100 (+0.084 to +0.115) | +0.142 (+0.120 to +0.164) |
| Timm | two-word planner | 0 | 2321 | +0.172 (+0.148 to +0.204) | +0.041 (+0.028 to +0.057) |

Controls (ZL): planner above fit K=20 in all three streams: FAIL. Bar B (own words, last-word-only) = +0.152.

### IT2a: 2465 lines

| Stream | Rule | Noise u | Lines | P, second-to-last (95% CI) | F, last (95% CI) |
|---|---|---:|---:|---|---|
| own words | greedy | 0 | 2441 | +0.101 (+0.079 to +0.124) | +0.132 (+0.103 to +0.163) |
| own words | greedy | 1 | 2454 | +0.091 (+0.071 to +0.112) | +0.105 (+0.084 to +0.128) |
| own words | threshold | 0 | 2443 | +0.069 (+0.056 to +0.083) | +0.034 (+0.023 to +0.045) |
| own words | threshold | 1 | 2454 | +0.060 (+0.050 to +0.070) | +0.031 (+0.020 to +0.042) |
| own words | fit | 0 | 2454 | +0.131 (+0.097 to +0.166) | +0.156 (+0.117 to +0.201) |
| own words | fit | 1 | 2461 | +0.110 (+0.092 to +0.129) | +0.141 (+0.113 to +0.173) |
| own words | fit K=20 | 0 | 2461 | +0.114 (+0.088 to +0.145) | +0.179 (+0.132 to +0.231) |
| own words | fit K=20 | 1 | 2462 | +0.098 (+0.072 to +0.124) | +0.148 (+0.121 to +0.177) |
| own words | two-word planner | 0 | 2462 | +0.172 (+0.136 to +0.222) | +0.063 (+0.045 to +0.088) |
| Naibbe | greedy | 0 | 2442 | +0.092 (+0.074 to +0.114) | +0.102 (+0.078 to +0.131) |
| Naibbe | greedy | 1 | 2454 | +0.075 (+0.059 to +0.091) | +0.098 (+0.083 to +0.117) |
| Naibbe | threshold | 0 | 2433 | +0.062 (+0.049 to +0.078) | +0.028 (+0.019 to +0.038) |
| Naibbe | threshold | 1 | 2454 | +0.054 (+0.043 to +0.068) | +0.032 (+0.022 to +0.042) |
| Naibbe | fit | 0 | 2453 | +0.109 (+0.083 to +0.139) | +0.134 (+0.104 to +0.172) |
| Naibbe | fit | 1 | 2462 | +0.088 (+0.068 to +0.108) | +0.112 (+0.087 to +0.139) |
| Naibbe | fit K=20 | 0 | 2456 | +0.102 (+0.079 to +0.128) | +0.167 (+0.126 to +0.213) |
| Naibbe | fit K=20 | 1 | 2463 | +0.082 (+0.067 to +0.098) | +0.133 (+0.107 to +0.162) |
| Naibbe | two-word planner | 0 | 2464 | +0.151 (+0.110 to +0.199) | +0.035 (+0.021 to +0.054) |
| Timm | greedy | 0 | 2433 | +0.097 (+0.080 to +0.116) | +0.118 (+0.094 to +0.144) |
| Timm | greedy | 1 | 2458 | +0.087 (+0.072 to +0.104) | +0.091 (+0.070 to +0.112) |
| Timm | threshold | 0 | 2430 | +0.067 (+0.055 to +0.080) | +0.045 (+0.035 to +0.059) |
| Timm | threshold | 1 | 2455 | +0.058 (+0.046 to +0.069) | +0.032 (+0.021 to +0.044) |
| Timm | fit | 0 | 2457 | +0.110 (+0.092 to +0.134) | +0.154 (+0.121 to +0.197) |
| Timm | fit | 1 | 2460 | +0.099 (+0.080 to +0.119) | +0.119 (+0.094 to +0.148) |
| Timm | fit K=20 | 0 | 2455 | +0.106 (+0.075 to +0.140) | +0.164 (+0.121 to +0.209) |
| Timm | fit K=20 | 1 | 2463 | +0.092 (+0.071 to +0.115) | +0.126 (+0.098 to +0.151) |
| Timm | two-word planner | 0 | 2461 | +0.165 (+0.123 to +0.210) | +0.030 (+0.014 to +0.051) |

Controls (IT2a): planner above fit K=20 in all three streams: FAIL. Bar B (own words, last-word-only) = +0.131.

### Control failure, recorded before the Voynich was rescored

The two-word planner does not separate from a strong last-word fitter. Planner P is +.188 (+.157 to +.223) vs fit K=20 at +.152 (CI upper +.179) on ZL own words, and +.172 (+.136 to +.222) vs +.114 (CI upper +.145) on IT2a own words. A strong last-word fit already gives the second-to-last word a slope near the planner's, and the planner gives up most of the last word's fit (F .03-.06). The Voynich is not scored.

Exploratory, from numbers already known: the Voynich's P (.150 ZL, .130 IT2a; T434b2) and F (.218, .179; T434b) match the fit K=20 pour of its own shuffled words at u = 0 (P .152 / .114, F .221 / .179). T434b's F stands above every Naibbe and Timm pour mostly because the Voynich's word lengths spread wider. Against its own words, a last-word-only fitter with 20 spellings to choose from, writing into its exact line widths, reproduces both slopes. Nothing in the line ends calls for planning beyond the last word.
