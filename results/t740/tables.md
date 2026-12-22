# T740: do paragraph-final lines get fewer doubtful marks per usable gap?

## Gate (thinning to .8 of the per-gap rate, 20 exchanged copies)

| Reading | Detected of 20 | Unthinned copies detected | Need | Testable |
|---|---|---|---|---|
| ZL | 20 | 0 | 16 | yes |
| GC | 19 | 2 | 16 | yes |

**Decision: mixed.** Room effect if both intervals lie below 1; gap count only if both include 1.

## Marks per gap against the page exchange

| Sample | Group | Reading | Pages | Gaps | Marks | Expected | Ratio | Low | High | Empty |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | Final | ZL | 206 | 3619 | 329 | 295.63 | 1.113 | 1.012 | 1.214 | 0 |
| All | Final | GC | 206 | 4276 | 379 | 329.63 | 1.150 | 1.052 | 1.250 | 0 |
| All | First | ZL | 206 | 5870 | 480 | 478.89 | 1.002 | 0.926 | 1.079 | 0 |
| All | First | GC | 206 | 6563 | 467 | 507.35 | 0.920 | 0.853 | 0.988 | 0 |
| All | Middle | ZL | 206 | 20182 | 1602 | 1635.76 | 0.979 | 0.953 | 1.005 | 0 |
| All | Middle | GC | 206 | 20520 | 1324 | 1332.17 | 0.994 | 0.962 | 1.028 | 0 |
| All | Final short | ZL | 206 | 2867 | 239 | 233.44 | 1.024 | 0.901 | 1.143 | 0 |
| All | Final short | GC | 206 | 3060 | 246 | 236.86 | 1.039 | 0.916 | 1.158 | 0 |
| All | Final long | ZL | 206 | 752 | 90 | 62.19 | 1.447 | 1.148 | 1.731 | 0 |
| All | Final long | GC | 206 | 1216 | 133 | 92.77 | 1.434 | 1.230 | 1.686 | 0 |
| A | Final | ZL | 114 | 926 | 105 | 83.49 | 1.258 | 1.043 | 1.476 | 0 |
| A | Final | GC | 114 | 936 | 66 | 56.07 | 1.177 | 0.914 | 1.439 | 0 |
| A | First | ZL | 114 | 1540 | 141 | 136.92 | 1.030 | 0.886 | 1.178 | 0 |
| A | First | GC | 114 | 1575 | 91 | 96.01 | 0.948 | 0.782 | 1.116 | 0 |
| A | Middle | ZL | 114 | 6564 | 538 | 563.58 | 0.955 | 0.912 | 0.996 | 0 |
| A | Middle | GC | 114 | 6925 | 422 | 426.92 | 0.988 | 0.946 | 1.032 | 0 |
| A | Final short | ZL | 114 | 666 | 64 | 59.10 | 1.083 | 0.815 | 1.346 | 0 |
| A | Final short | GC | 114 | 673 | 42 | 40.72 | 1.031 | 0.740 | 1.328 | 0 |
| A | Final long | ZL | 114 | 260 | 41 | 24.39 | 1.681 | 1.174 | 2.151 | 0 |
| A | Final long | GC | 114 | 263 | 24 | 15.36 | 1.563 | 1.015 | 2.140 | 0 |
| B | Final | ZL | 82 | 2605 | 219 | 208.56 | 1.050 | 0.934 | 1.161 | 0 |
| B | Final | GC | 82 | 3265 | 308 | 270.23 | 1.140 | 1.028 | 1.246 | 0 |
| B | First | ZL | 82 | 4207 | 338 | 337.34 | 1.002 | 0.922 | 1.087 | 0 |
| B | First | GC | 82 | 4873 | 370 | 405.42 | 0.913 | 0.844 | 0.988 | 0 |
| B | Middle | ZL | 82 | 13389 | 1050 | 1060.36 | 0.990 | 0.957 | 1.024 | 0 |
| B | Middle | GC | 82 | 13381 | 888 | 889.49 | 0.998 | 0.955 | 1.042 | 0 |
| B | Final short | ZL | 82 | 2170 | 174 | 172.75 | 1.007 | 0.877 | 1.132 | 0 |
| B | Final short | GC | 82 | 2353 | 202 | 194.05 | 1.041 | 0.903 | 1.167 | 0 |
| B | Final long | ZL | 82 | 435 | 45 | 35.82 | 1.256 | 0.926 | 1.600 | 0 |
| B | Final long | GC | 82 | 912 | 106 | 76.18 | 1.391 | 1.163 | 1.687 | 0 |

## Exchange check, all pages (10,000 exchanges, Random(740))

| Group | Reading | Exact mean | Simulated mean | Null SD | Lower tail p |
|---|---|---:|---:|---:|---:|
| Final | ZL | 295.63 | 295.81 | 15.25 | 0.9859 |
| Final | GC | 329.63 | 329.80 | 15.87 | 0.9991 |
| First | ZL | 478.89 | 479.13 | 18.08 | 0.5297 |
| First | GC | 507.35 | 507.52 | 18.26 | 0.0143 |
| Middle | ZL | 1635.76 | 1636.05 | 20.44 | 0.0506 |
| Middle | GC | 1332.17 | 1332.28 | 20.27 | 0.3522 |
| Final short | ZL | 233.44 | 233.52 | 13.81 | 0.6663 |
| Final short | GC | 236.86 | 236.90 | 13.93 | 0.7522 |
| Final long | ZL | 62.19 | 62.20 | 7.16 | 0.9999 |
| Final long | GC | 92.77 | 92.58 | 8.88 | 1.0000 |
