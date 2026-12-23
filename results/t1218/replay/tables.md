# T751 · Tables

Gate — untestable, 15/20 detections. Every estimate below is descriptive; the call is untestable.

## Inventory

| Sample | Lines | Pages | ZL gaps | ZL doubtful | IT2a joins | Inner positions | IT2a inner cuts |
|---|---|---|---|---|---|---|---|
| All | 2069 | 195 | 14574 | 1163 | 467 | 58796 | 209 |
| A | 684 | 107 | 3509 | 310 | 163 | 13222 | 51 |
| B | 1349 | 80 | 10885 | 847 | 296 | 44832 | 156 |

## Frame

| Frame lines | Readable in both | Matched glyph string |
|---|---|---|
| 4119 | 3235 | 2069 |

## Correlations

| Sample | Statistic | Pairs | Spearman | Null mean | Upper-p |
|---|---|---|---|---|---|
| All | IT2a join vs ZL doubtful, matched gaps (decides) | 46 | +0.8890 | +0.5197 | 0.0001 |
| All | IT2a join vs GC2a | 46 | +0.8780 | +0.4628 | 0.0001 |
| All | IT2a join vs ZL3b all lines | 46 | +0.8652 | +0.5006 | 0.0001 |
| All | IT2a inner-cut rate vs ZL doubtful | 26 | -0.4956 | +0.0505 | 0.9982 |
| All | ZL doubtful vs GC2a, matched ZL and T745 GC2a, no test | 46 | +0.9300 | | |
| A | IT2a join vs ZL doubtful, matched gaps (decides) | 31 | +0.9116 | +0.4234 | 0.0001 |
| A | IT2a join vs GC2a | 31 | +0.8769 | +0.3797 | 0.0001 |
| A | IT2a join vs ZL3b all lines | 31 | +0.8920 | +0.4370 | 0.0001 |
| A | IT2a inner-cut rate vs ZL doubtful | 15 | -0.5806 | +0.1432 | 0.9985 |
| A | ZL doubtful vs GC2a, matched ZL and T745 GC2a, no test | 31 | +0.8699 | | |
| B | IT2a join vs ZL doubtful, matched gaps (decides) | 37 | +0.8504 | +0.3449 | 0.0001 |
| B | IT2a join vs GC2a | 37 | +0.8691 | +0.3443 | 0.0001 |
| B | IT2a join vs ZL3b all lines | 37 | +0.8378 | +0.3660 | 0.0001 |
| B | IT2a inner-cut rate vs ZL doubtful | 19 | -0.1572 | +0.0826 | 0.8488 |
| B | ZL doubtful vs GC2a, matched ZL and T745 GC2a, no test | 37 | +0.9183 | | |

## Post hoc: joins at ZL period gaps only

Not in the plan, and the gate did not cover it. IT2a joins among ZL gaps without a comma, exchanged within the line, against ZL's doubtful rate.

| Sample | Comma gaps | Joined | Period gaps | Joined | Pairs | Spearman | Null mean | Upper-p |
|---|---|---|---|---|---|---|---|---|
| All | 1163 | 416 | 13411 | 51 | 42 | +0.6863 | +0.1304 | 0.0001 |
| A | 310 | 142 | 3199 | 21 | 28 | +0.3459 | +0.1179 | 0.0738 |
| B | 847 | 270 | 10038 | 26 | 36 | +0.6641 | -0.0314 | 0.0001 |

## All pairs

Pairs with at least 30 ZL gaps on matched lines, sample All, in order of ZL doubtful rate.

| Left | Right | ZL gaps | ZL doubtful % | IT2a join % | Exchange join % | GC2a doubtful % | GC2a gaps | Inner positions | IT2a inner cut % |
|---|---|---|---|---|---|---|---|---|---|
| o | l/r | 145 | 44.1 | 33.8 | 8.2 | 41.8 | 378 | 3650 | 0.1 |
| o | gallows | 96 | 43.8 | 33.3 | 9.2 | 47.2 | 299 | 4890 | 0.1 |
| other | other | 39 | 41.0 | 43.6 | 10.2 | 50.7 | 152 | 24522 | 0.0 |
| o | other | 35 | 40.0 | 37.1 | 10.3 | 43.4 | 122 | 507 | 0.4 |
| other | a | 35 | 40.0 | 20.0 | 7.0 | 58.8 | 199 | 4497 | 0.1 |
| o | d | 42 | 38.1 | 14.3 | 5.5 | 52.6 | 251 | 849 | 0.8 |
| s | a | 117 | 35.9 | 21.4 | 4.9 | 24.4 | 349 | 222 | 0.0 |
| l | a | 65 | 33.8 | 4.6 | 2.1 | 30.0 | 207 | 154 | 3.9 |
| r | a | 398 | 27.6 | 9.3 | 3.9 | 16.8 | 1040 | 266 | 4.5 |
| o | ch/sh | 53 | 26.4 | 13.2 | 4.8 | 14.2 | 162 | 87 | 1.1 |
| l | gallows | 295 | 26.1 | 8.1 | 3.8 | 22.1 | 665 | 686 | 2.9 |
| other | ch/sh | 83 | 21.7 | 22.9 | 7.1 | 27.0 | 282 | 1822 | 0.1 |
| l | other | 122 | 18.9 | 11.5 | 6.1 | 11.7 | 309 | 275 | 1.8 |
| y | gallows | 559 | 16.3 | 5.0 | 3.9 | 9.7 | 1234 | 519 | 2.5 |
| l | ch/sh | 849 | 15.4 | 4.4 | 3.3 | 9.2 | 1857 | 558 | 7.5 |
| r | other | 130 | 15.4 | 7.7 | 6.1 | 5.5 | 311 | 103 | 1.9 |
| l | d | 264 | 14.8 | 1.5 | 3.1 | 8.6 | 639 | 181 | 6.1 |
| s | o | 97 | 14.4 | 10.3 | 4.8 | 8.6 | 269 | 173 | 0.6 |
| other | o | 67 | 11.9 | 9.0 | 5.4 | 14.6 | 192 | 6550 | 0.0 |
| s | ch/sh | 83 | 10.8 | 9.6 | 5.1 | 3.6 | 249 | 40 | 5.0 |
| n | a | 115 | 10.4 | 0.0 | 3.2 | 1.7 | 240 | 6 | 66.7 |
| l | l/r | 137 | 8.8 | 2.9 | 3.6 | 4.4 | 248 | 34 | 0.0 |
| l | o | 460 | 8.0 | 2.8 | 2.9 | 6.1 | 965 | 268 | 1.5 |
| r | o | 555 | 7.4 | 2.3 | 3.0 | 3.4 | 1253 | 159 | 4.4 |
| m/g | ch/sh | 41 | 7.3 | 2.4 | 4.9 | 0.0 | 95 | 1 | 0.0 |
| o | q | 42 | 7.1 | 4.8 | 2.9 | 6.8 | 88 | 4 | 0.0 |
| r | ch/sh | 718 | 6.3 | 1.1 | 2.6 | 2.6 | 1594 | 75 | 10.7 |
| n | other | 136 | 5.9 | 1.5 | 4.7 | 2.1 | 328 | 6 | 33.3 |
| r | gallows | 92 | 5.4 | 0.0 | 3.1 | 3.1 | 224 | 8 | 37.5 |
| n | d | 160 | 5.0 | 0.0 | 4.0 | 1.4 | 361 | 2 | 50.0 |
| y | d | 519 | 4.8 | 2.3 | 3.0 | 2.4 | 1170 | 59 | 6.8 |
| y | l/r | 607 | 4.8 | 0.7 | 3.1 | 3.0 | 1024 | 24 | 33.3 |
| y | a | 44 | 4.5 | 2.3 | 2.5 | 5.8 | 103 | 7 | 14.3 |
| r | d | 76 | 3.9 | 0.0 | 3.3 | 1.9 | 211 | 9 | 55.6 |
| y | ch/sh | 1146 | 3.4 | 2.2 | 3.0 | 2.3 | 2293 | 175 | 2.9 |
| l | q | 192 | 3.1 | 0.0 | 1.8 | 0.5 | 404 | 1 | 0.0 |
| y | other | 291 | 3.1 | 0.3 | 3.6 | 0.6 | 706 | 21 | 4.8 |
| r | l/r | 36 | 2.8 | 0.0 | 3.6 | 1.4 | 70 | 8 | 0.0 |
| n | o | 746 | 1.7 | 0.1 | 2.7 | 0.5 | 1469 | 12 | 33.3 |
| other | q | 58 | 1.7 | 0.0 | 1.7 | 0.0 | 110 | 0 | 0.0 |
| y | q | 1940 | 1.0 | 0.0 | 2.1 | 0.1 | 3415 | 6 | 66.7 |
| r | q | 111 | 0.9 | 0.9 | 2.8 | 0.0 | 242 | 0 | 0.0 |
| y | o | 1141 | 0.5 | 0.1 | 2.6 | 0.3 | 2304 | 20 | 10.0 |
| n | ch/sh | 1028 | 0.3 | 0.0 | 2.4 | 0.1 | 1915 | 2 | 50.0 |
| n | q | 209 | 0.0 | 0.0 | 3.4 | 0.0 | 379 | 0 | 0.0 |
| n | gallows | 126 | 0.0 | 0.0 | 2.4 | 0.4 | 262 | 1 | 100.0 |
