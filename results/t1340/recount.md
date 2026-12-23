# T1340 recount

Options: `{"boot": "randrange", "opening": "first", "order": "name", "pages": "rv", "para": "both", "ref_opening": "readable", "sec_reader": "t632", "tilde": "split", "ztilde": "join"}`

## Inventory

| Section | Lines | Missing | Unequal | Equal | Unreadable-open | No-rest | Kept | Kept-share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 1557 | 0 | 707 | 850 | 35 | 7 | 808 | 51.89% |
| B | 2467 | 1 | 1356 | 1110 | 29 | 13 | 1068 | 43.29% |
| AB | 4024 | 1 | 2063 | 1960 | 64 | 20 | 1876 | 46.62% |

## Position coverage

| Section | Group | ZL | Equal | Readable-all | Used | Used/ZL |
| --- | --- | --- | --- | --- | --- | --- |
| A | First | 1557 | 850 | 815 | 808 | 51.89% |
| A | Rest | 9780 | 4686 | 4523 | 4328 | 44.25% |
| B | First | 2467 | 1110 | 1081 | 1068 | 43.29% |
| B | Rest | 20682 | 8581 | 8446 | 8230 | 39.79% |
| AB | First | 4024 | 1960 | 1896 | 1876 | 46.62% |
| AB | Rest | 30462 | 13267 | 12969 | 12558 | 41.23% |

## Agreement and bootstrap interval in points

| Section | Pages | First | Initial-% | Rest | Rest-% | Gap | Low | High | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 112 | 802/808 | 99.257% | 4241/4328 | 97.990% | +1.268 | +0.559 | +1.958 | as reliable |
| B | 82 | 1054/1068 | 98.689% | 8039/8230 | 97.679% | +1.010 | +0.035 | +1.993 | as reliable |
| AB | 194 | 1856/1876 | 98.934% | 12280/12558 | 97.786% | +1.148 | +0.487 | +1.808 | as reliable |

## Controls

ZL against itself: first 3939/3939, rest 29788/29788

Opening trials (k=197): min -5.001 max -5.001, passes 20/20

Any-position trials (k=1686): min -0.865 max +0.601, passes 20/20

Synthetic: `{"identical": [2, 2, 2, 6, 6], "known_gap": -9.999999999999998, "missing_rest": [2, 2, 5, 5], "multiletter": [2, 2, 5, 6], "unequal": [1, 1]}`

## ZL later lines

| Sample | Section | Glyph | T632 | Open/total | Share | Relative-change | Within-20% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Test | A | y | 37.073% | 118/284 | 41.549% | +12.07% | yes |
| Test | A | t | 31.102% | 41/121 | 33.884% | +8.94% | yes |
| Test | A | ch | 4.189% | 43/965 | 4.456% | +6.38% | yes |
| Test | B | y | 41.351% | 129/338 | 38.166% | -7.70% | yes |
| Test | B | t | 33.907% | 70/175 | 40.000% | +17.97% | yes |
| Test | B | ch | 1.990% | 25/1180 | 2.119% | +6.48% | yes |
| Test-unanimous | A | y | 37.073% | 117/283 | 41.343% | +11.52% | yes |
| Test-unanimous | A | t | 31.102% | 41/120 | 34.167% | +9.85% | yes |
| Test-unanimous | A | ch | 4.189% | 42/958 | 4.384% | +4.66% | yes |
| Test-unanimous | B | y | 41.351% | 128/337 | 37.982% | -8.15% | yes |
| Test-unanimous | B | t | 33.907% | 70/174 | 40.230% | +18.65% | yes |
| Test-unanimous | B | ch | 1.990% | 25/1174 | 2.129% | +7.02% | yes |
| All-unanimous | A | y | 37.073% | 218/583 | 37.393% | +0.86% | yes |
| All-unanimous | A | t | 31.102% | 79/248 | 31.855% | +2.42% | yes |
| All-unanimous | A | ch | 4.189% | 66/1811 | 3.644% | -13.00% | yes |
| All-unanimous | B | y | 41.351% | 341/821 | 41.535% | +0.44% | yes |
| All-unanimous | B | t | 33.907% | 137/398 | 34.422% | +1.52% | yes |
| All-unanimous | B | ch | 1.990% | 55/2844 | 1.934% | -2.81% | yes |

T632 reference counts (open/total): `{"A": {"ch": [79, 1886], "t": [79, 254], "y": [228, 615]}, "B": {"ch": [58, 2915], "t": [138, 407], "y": [349, 844]}}`

## Own standard errors of the bounds (50 repeats of 2,000 draws)

- A: low 0.0210, high 0.0230
- B: low 0.0276, high 0.0283
- AB: low 0.0203, high 0.0210
