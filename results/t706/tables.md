# T706 tables

Verdict: **partial**.

The last row or column is T703's margin habit without the room check, from its records. It is not an arm here.

## D per seed and arm

Band -0.089 to +0.111. ZL A +0.011 (-0.065 to +0.087).

| Arm | 980 | 981 | 982 | 983 | 984 | Median | In band |
|---|---:|---:|---:|---:|---:|---:|---:|
| q 0 | +0.251 | +0.213 | +0.280 | +0.226 | +0.281 | +0.251 | no |
| q 1 | +0.032 | +0.004 | +0.016 | +0.069 | -0.049 | +0.016 | yes |
| q 1, p 1 | -0.231 | -0.269 | -0.278 | -0.254 | -0.224 | -0.254 | no |
| p 1, q 0 (T703) | +0.116 | +0.007 | +0.083 | +0.051 | +0.094 | +0.083 | yes |

## The 12 fitted traits

Median value over seeds, then the number of seeds in the Voynich band. Drift shows rho.

| Trait | Voynich | q 0 | n0 | q 1 | n | Reading | q 1, p 1 | n | Reading | p 1, q 0 (T703) | n | Reading |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edge MI excess | 0.119 | 0.101 | 5 | 0.095 | 4 | kept | 0.097 | 5 | kept | 0.103 | 5 | kept |
| R (edge / within-word) | 0.084 | 0.069 | 4 | 0.064 | 4 | kept | 0.066 | 5 | kept | 0.071 | 4 | kept |
| Line reset (across / within) | 0.005 | 0.033 | 4 | 0.100 | 5 | kept | 0.098 | 3 | neither | 0.143 | 3 | neither |
| Word-pair MI excess | 0.060 | 0.066 | 5 | 0.067 | 4 | kept | 0.073 | 4 | kept | 0.061 | 5 | kept |
| Near-repeat excess | 0.249 | 0.324 | 2 | 0.359 | 0 | lost | 0.306 | 3 | kept | 0.317 | 1 | neither |
| Types with a one-edit neighbor | 0.999 | 0.986 | 5 | 0.989 | 5 | kept | 0.990 | 5 | kept | 0.987 | 5 | kept |
| Halves MI / entropy | 0.189 | 0.237 | 2 | 0.238 | 0 | lost | 0.236 | 3 | kept | 0.240 | 2 | kept |
| Vocabulary drift (rho, p) | 0.267 | 0.252 | 5 | 0.187 | 5 | kept | 0.229 | 5 | kept | 0.235 | 5 | kept |
| Types per 10k tokens | 2966 | 3197 | 5 | 3140 | 5 | kept | 3149 | 5 | kept | 3210 | 5 | kept |
| End lock MF | 0.775 | 0.713 | 5 | 0.717 | 5 | kept | 0.713 | 5 | kept | 0.699 | 5 | kept |
| Word-length CV (signs) | 0.390 | 0.418 | 5 | 0.401 | 5 | kept | 0.408 | 5 | kept | 0.421 | 5 | kept |
| Last-sign share R_last | 0.491 | 0.585 | 5 | 0.577 | 5 | kept | 0.568 | 5 | kept | 0.579 | 5 | kept |

## D by what ends the line

Means over the five seeds. Lines are those T667 keeps. Contribution is share times mean D; the overrun-break
rows add up to the text's D.

### q 0

| Room left at the break | Last word | Lines | Share | Mean D | Contribution |
|---|---|---:|---:|---:|---:|
| below 0 | one unit | 0 | 0.0% | — | +0.000 |
| below 0 | run together | 81 | 8.4% | +2.572 | +0.216 |
| below 0 | any | 81 | 8.4% | +2.572 | +0.216 |
| 0 to 2 | one unit | 356 | 36.9% | -0.120 | -0.044 |
| 0 to 2 | run together | 26 | 2.7% | +2.422 | +0.066 |
| 0 to 2 | any | 383 | 39.7% | +0.054 | +0.021 |
| 2 to 4 | one unit | 304 | 31.5% | -0.145 | -0.046 |
| 2 to 4 | run together | 23 | 2.4% | +2.453 | +0.058 |
| 2 to 4 | any | 327 | 33.8% | +0.036 | +0.012 |
| 4 or more | one unit | 164 | 17.0% | -0.168 | -0.028 |
| 4 or more | run together | 11 | 1.1% | +2.676 | +0.029 |
| 4 or more | any | 175 | 18.1% | +0.005 | +0.001 |
| any | one unit | 824 | 85.4% | -0.139 | -0.119 |
| any | run together | 140 | 14.6% | +2.533 | +0.369 |
| any | any | 965 | 100.0% | +0.250 | +0.250 |
| paragraph end | any | 136 | — | +0.102 | — |

### q 1

| Room left at the break | Last word | Lines | Share | Mean D | Contribution |
|---|---|---:|---:|---:|---:|
| below 0 | one unit | 0 | 0.0% | — | +0.000 |
| below 0 | run together | 0 | 0.0% | — | +0.000 |
| below 0 | any | 0 | 0.0% | — | +0.000 |
| 0 to 2 | one unit | 377 | 38.5% | -0.167 | -0.064 |
| 0 to 2 | run together | 35 | 3.6% | +2.462 | +0.088 |
| 0 to 2 | any | 412 | 42.1% | +0.055 | +0.024 |
| 2 to 4 | one unit | 352 | 35.9% | -0.151 | -0.054 |
| 2 to 4 | run together | 22 | 2.2% | +2.465 | +0.054 |
| 2 to 4 | any | 373 | 38.1% | +0.001 | +0.000 |
| 4 or more | one unit | 182 | 18.6% | -0.199 | -0.037 |
| 4 or more | run together | 12 | 1.2% | +2.228 | +0.028 |
| 4 or more | any | 194 | 19.8% | -0.047 | -0.009 |
| any | one unit | 911 | 93.0% | -0.167 | -0.155 |
| any | run together | 69 | 7.0% | +2.421 | +0.170 |
| any | any | 980 | 100.0% | +0.014 | +0.014 |
| paragraph end | any | 130 | — | +0.014 | — |

### q 1, p 1

| Room left at the break | Last word | Lines | Share | Mean D | Contribution |
|---|---|---:|---:|---:|---:|
| below 0 | one unit | 0 | 0.0% | — | +0.000 |
| below 0 | run together | 0 | 0.0% | — | +0.000 |
| below 0 | any | 0 | 0.0% | — | +0.000 |
| 0 to 2 | one unit | 581 | 59.8% | -0.468 | -0.280 |
| 0 to 2 | run together | 32 | 3.3% | +2.210 | +0.074 |
| 0 to 2 | any | 614 | 63.2% | -0.326 | -0.206 |
| 2 to 4 | one unit | 274 | 28.2% | -0.282 | -0.080 |
| 2 to 4 | run together | 17 | 1.8% | +2.533 | +0.044 |
| 2 to 4 | any | 291 | 29.9% | -0.118 | -0.035 |
| 4 or more | one unit | 64 | 6.6% | -0.234 | -0.016 |
| 4 or more | run together | 3 | 0.3% | +1.952 | +0.006 |
| 4 or more | any | 67 | 6.9% | -0.143 | -0.010 |
| any | one unit | 919 | 94.6% | -0.396 | -0.375 |
| any | run together | 52 | 5.4% | +2.301 | +0.124 |
| any | any | 971 | 100.0% | -0.251 | -0.251 |
| paragraph end | any | 135 | — | -0.013 | — |

### p 1, q 0 (T703)

| Room left at the break | Last word | Lines | Share | Mean D | Contribution |
|---|---|---:|---:|---:|---:|
| below 0 | one unit | 0 | 0.0% | — | +0.000 |
| below 0 | run together | 90 | 9.3% | +2.447 | +0.226 |
| below 0 | any | 90 | 9.3% | +2.447 | +0.226 |
| 0 to 2 | one unit | 520 | 53.6% | -0.398 | -0.213 |
| 0 to 2 | run together | 29 | 3.0% | +2.297 | +0.069 |
| 0 to 2 | any | 549 | 56.6% | -0.255 | -0.144 |
| 2 to 4 | one unit | 252 | 26.0% | -0.244 | -0.063 |
| 2 to 4 | run together | 17 | 1.8% | +2.488 | +0.044 |
| 2 to 4 | any | 269 | 27.7% | -0.069 | -0.019 |
| 4 or more | one unit | 57 | 5.9% | -0.149 | -0.009 |
| 4 or more | run together | 6 | 0.6% | +2.596 | +0.016 |
| 4 or more | any | 63 | 6.5% | +0.114 | +0.007 |
| any | one unit | 828 | 85.4% | -0.334 | -0.285 |
| any | run together | 142 | 14.6% | +2.428 | +0.355 |
| any | any | 970 | 100.0% | +0.070 | +0.070 |
| paragraph end | any | 143 | — | +0.042 | — |

## Beside

Join rate is joins made over units written. Split share is T592's, on the whole section.

| Arm | Seed | Joins | Join rate | Refused | Refused, same line | Extra words | Split share | Paragraph-final D | First-word D | Raw D | Recovered | Words | Lines |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| q 0 | 980 | 954 | 7.85% | 0 | 0 | 0 | 14.6% | +0.050 | -0.162 | +0.219 | 99.26% | 11194 | 1649 |
| q 0 | 981 | 943 | 7.77% | 0 | 0 | 0 | 15.9% | +0.093 | -0.101 | +0.203 | 99.28% | 11194 | 1625 |
| q 0 | 982 | 951 | 7.83% | 0 | 0 | 0 | 17.3% | +0.154 | -0.188 | +0.221 | 99.35% | 11194 | 1644 |
| q 0 | 983 | 966 | 7.94% | 0 | 0 | 0 | 14.3% | +0.145 | -0.192 | +0.219 | 99.38% | 11194 | 1640 |
| q 0 | 984 | 1003 | 8.22% | 0 | 0 | 0 | 14.2% | +0.067 | -0.199 | +0.255 | 99.39% | 11194 | 1639 |
| q 1 | 980 | 831 | 6.91% | 114 | 0 | 1 | 14.5% | -0.068 | -0.163 | +0.005 | 99.34% | 11195 | 1658 |
| q 1 | 981 | 826 | 6.87% | 109 | 0 | 3 | 15.7% | +0.027 | -0.142 | +0.013 | 99.39% | 11197 | 1645 |
| q 1 | 982 | 821 | 6.83% | 116 | 0 | 2 | 16.0% | +0.089 | -0.150 | -0.003 | 99.33% | 11196 | 1636 |
| q 1 | 983 | 835 | 6.94% | 124 | 0 | 0 | 15.3% | +0.031 | -0.142 | +0.033 | 99.31% | 11194 | 1645 |
| q 1 | 984 | 881 | 7.30% | 109 | 0 | 0 | 14.7% | -0.011 | -0.089 | -0.023 | 99.35% | 11194 | 1641 |
| q 1, p 1 | 980 | 824 | 6.85% | 120 | 21 | 3 | 15.1% | +0.035 | -0.096 | -0.234 | 99.40% | 11197 | 1583 |
| q 1, p 1 | 981 | 788 | 6.57% | 144 | 31 | 4 | 15.6% | -0.084 | -0.104 | -0.237 | 99.36% | 11198 | 1574 |
| q 1, p 1 | 982 | 795 | 6.63% | 141 | 37 | 4 | 16.3% | -0.019 | -0.129 | -0.274 | 99.28% | 11198 | 1575 |
| q 1, p 1 | 983 | 814 | 6.78% | 144 | 37 | 2 | 15.0% | -0.049 | -0.134 | -0.256 | 99.27% | 11196 | 1572 |
| q 1, p 1 | 984 | 841 | 6.99% | 149 | 34 | 2 | 14.7% | +0.054 | -0.102 | -0.256 | 99.33% | 11196 | 1576 |
| p 1, q 0 (T703) | 980 | — | — | — | — | — | 16.4% | +0.063 | -0.178 | +0.099 | 99.33% | 11194 | 1582 |
| p 1, q 0 (T703) | 981 | — | — | — | — | — | 16.9% | +0.096 | -0.126 | +0.007 | 99.40% | 11194 | 1571 |
| p 1, q 0 (T703) | 982 | — | — | — | — | — | 17.8% | +0.153 | -0.134 | +0.057 | 99.37% | 11194 | 1582 |
| p 1, q 0 (T703) | 983 | — | — | — | — | — | 14.8% | -0.138 | -0.136 | +0.020 | 99.31% | 11194 | 1576 |
| p 1, q 0 (T703) | 984 | — | — | — | — | — | 15.0% | +0.036 | -0.162 | +0.049 | 99.21% | 11194 | 1589 |

| Text | Median D | Join rate | Split share | Paragraph-final D | First-word D | Lines |
|---|---:|---:|---:|---:|---:|---:|
| ZL A | +0.011 | — | 33.2% | +0.465 | +0.181 | — |
| q 0 | +0.251 | 7.85% | 14.6% | +0.093 | -0.188 | 1640 |
| q 1 | +0.016 | 6.91% | 15.3% | +0.027 | -0.142 | 1645 |
| q 1, p 1 | -0.254 | 6.78% | 15.1% | -0.019 | -0.104 | 1575 |
| p 1, q 0 (T703) | +0.083 | — | 16.4% | +0.063 | -0.136 | 1582 |
