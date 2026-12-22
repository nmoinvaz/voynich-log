# T746: do all long lines carry extra doubtful marks per gap, or only paragraph-final ones?

## Gate (long final lines' per-gap rate raised by 1.3, 20 exchanged copies)

| Reading | Detected of 20 | Unraised copies detected | Need | Testable |
|---|---|---|---|---|
| ZL | 16 | 0 | 16 | yes |
| GC | 17 | 0 | 16 | yes |

**Decision: final-specific.** Final-specific if both difference intervals lie above 0; length-general if both include 0 and both long-middle intervals lie above 1.

## Marks per gap against the page exchange

| Sample | Group | Reading | Pages | Gaps | Marks | Expected | Ratio | Low | High |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Long final | ZL | 206 | 752 | 90 | 62.19 | 1.447 | 1.154 | 1.738 |
| All | Long final | GC | 206 | 1216 | 133 | 92.77 | 1.434 | 1.230 | 1.687 |
| All | Long middle | ZL | 206 | 16431 | 1438 | 1334.04 | 1.078 | 1.043 | 1.114 |
| All | Long middle | GC | 206 | 16390 | 1190 | 1075.07 | 1.107 | 1.063 | 1.155 |
| All | Long first | ZL | 206 | 4292 | 398 | 350.41 | 1.136 | 1.048 | 1.227 |
| All | Long first | GC | 206 | 4742 | 409 | 373.59 | 1.095 | 1.015 | 1.180 |
| A | Long final | ZL | 114 | 260 | 41 | 24.39 | 1.681 | 1.197 | 2.172 |
| A | Long final | GC | 114 | 263 | 24 | 15.36 | 1.563 | 1.001 | 2.117 |
| A | Long middle | ZL | 114 | 5265 | 480 | 454.63 | 1.056 | 0.994 | 1.109 |
| A | Long middle | GC | 114 | 5548 | 387 | 340.66 | 1.136 | 1.079 | 1.196 |
| A | Long first | ZL | 114 | 1097 | 114 | 97.51 | 1.169 | 0.989 | 1.361 |
| A | Long first | GC | 114 | 1112 | 73 | 69.65 | 1.048 | 0.847 | 1.258 |
| B | Long final | ZL | 82 | 435 | 45 | 35.82 | 1.256 | 0.896 | 1.630 |
| B | Long final | GC | 82 | 912 | 106 | 76.18 | 1.391 | 1.168 | 1.670 |
| B | Long middle | ZL | 82 | 10989 | 947 | 870.66 | 1.088 | 1.042 | 1.132 |
| B | Long middle | GC | 82 | 10682 | 794 | 722.80 | 1.099 | 1.035 | 1.161 |
| B | Long first | ZL | 82 | 3098 | 283 | 249.70 | 1.133 | 1.038 | 1.235 |
| B | Long first | GC | 82 | 3542 | 331 | 299.09 | 1.107 | 1.020 | 1.202 |

## Paired difference of ratios (paired page bootstrap, 2,000 draws, Random(746))

| Sample | Reading | Final minus middle | Low | High | Final minus first | Low | High | Empty draws |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | ZL | 0.369 | 0.070 | 0.669 | 0.311 | 0.015 | 0.612 | 0 |
| All | GC | 0.327 | 0.095 | 0.593 | 0.339 | 0.105 | 0.614 | 0 |
| A | ZL | 0.625 | 0.119 | 1.119 | 0.512 | -0.042 | 1.039 | 0 |
| A | GC | 0.427 | -0.176 | 1.027 | 0.515 | -0.101 | 1.147 | 0 |
| B | ZL | 0.169 | -0.208 | 0.548 | 0.123 | -0.236 | 0.493 | 0 |
| B | GC | 0.293 | 0.034 | 0.600 | 0.285 | 0.033 | 0.589 | 0 |

## Mean relative gap position of the marks (0 first gap, 1 last gap) against the exchange expectation

| Sample | Reading | Final obs | Final exp | Final excess (low, high) | Middle obs | Middle exp | Middle excess (low, high) | Difference (low, high) |
|---|---|---:|---:|---|---:|---:|---|---|
| All | ZL | 0.479 | 0.500 | -0.021 (-0.089, 0.045) | 0.546 | 0.500 | 0.046 (0.030, 0.060) | -0.067 (-0.136, 0.001) |
| All | GC | 0.493 | 0.500 | -0.007 (-0.068, 0.058) | 0.509 | 0.500 | 0.009 (-0.011, 0.031) | -0.016 (-0.085, 0.052) |
| A | ZL | 0.478 | 0.500 | -0.022 (-0.147, 0.081) | 0.553 | 0.500 | 0.053 (0.026, 0.079) | -0.075 (-0.200, 0.034) |
| A | GC | 0.574 | 0.500 | 0.074 (-0.130, 0.246) | 0.520 | 0.500 | 0.020 (-0.009, 0.052) | 0.054 (-0.151, 0.234) |
| B | ZL | 0.477 | 0.500 | -0.023 (-0.102, 0.057) | 0.545 | 0.500 | 0.045 (0.027, 0.063) | -0.068 (-0.151, 0.020) |
| B | GC | 0.467 | 0.500 | -0.033 (-0.091, 0.029) | 0.503 | 0.500 | 0.003 (-0.022, 0.029) | -0.036 (-0.104, 0.038) |

## Exchange check, all pages (10,000 exchanges, Random(746))

| Group | Reading | Exact mean | Simulated mean | Null SD | Upper tail p |
|---|---|---:|---:|---:|---:|
| Long final | ZL | 62.19 | 62.16 | 7.27 | 0.0005 |
| Long final | GC | 92.77 | 92.76 | 8.79 | 0.0001 |
| Long middle | ZL | 1334.04 | 1333.76 | 22.74 | 0.0001 |
| Long middle | GC | 1075.07 | 1074.57 | 21.62 | 0.0001 |
| Long first | ZL | 350.41 | 350.31 | 15.86 | 0.0022 |
| Long first | GC | 373.59 | 373.88 | 16.38 | 0.0185 |
