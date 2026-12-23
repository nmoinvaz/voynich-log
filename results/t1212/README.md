# T1212 · Replay of T734

**Supported.** Every decisive number reproduces. 81 of 83 files T734 committed are
byte-identical on replay, and 25,541 of 25,543 numbers in those files are equal.
The replay was full ([plan](plan.md)). Two files are not byte-identical:

- the graph, in its footnote's host line only
- `all/t419b/t419b.md`, in two control cells that are not decisive

## The two differing cells

| Logged and replayed line | Layout | Logged | Replayed | Seeds 0-9 | Must be below |
|---|---|---:|---:|---|---:|
| `all/t419b/t419b.md:24` | A | 0.40 | 0.38 | 0.38 to 0.40 | 0.42 |
| `all/t419b/t419b.md:25` | B | 0.34 | 0.35 | 0.34 to 0.36 | 0.40 |

The column is T419b's no-class plant Q3. `plant_none` (`scripts/t419b_paradigms.py:155`) walks a
set of strings, so the value follows Python's hash seed. The control passes under every seed
tried, and no reading, row or finding changes. Seed 4 reproduces T734's file byte for byte.
T821 saw the same cell move. The reruns are in [t419b_seeds.txt](t419b_seeds.txt).

## Text slip

Not a replay difference: F833 gives A's original distance as +1.48 SE. The computed value is
+1.4747, so +1.47. T734's README rounds it to +1.475 and F833 rounded that again. It sits
at `findings.csv:834`; the value is at `results/t734/tables.md:18` and at the same line of the
replay. No call rests on it.

![Replayed contrasts](replay/t734.svg)

## Findings row F833

| Source | Quantity | Logged | Replayed | Match |
|---|---|---|---|---|
| F833 | A GC original, A all joined, ZL | .078 to .050 against ZL's .049 | 0.078285 / 0.050013 / 0.048909 | yes |
| F833 | A all joined distance and cutoff | +0.07 paired SE, below the .062 line | 0.073583 / 0.062 | yes |
| F833 | A selective | .063 (+0.99 SE) | 0.062805 / 0.994125 | yes |
| F833 | B original, all joined, ZL | B falls from .069 to .048 against ZL's .049 | 0.068965 / 0.048116 / 0.049382 | yes |
| F833 | Joined rows replicating | 36 of | 36 | yes |
| F833 | Joined testable rows | 40 testable panel rows | 40 | yes |
| F833 | A paired SE, all joined | .0150 (all joined) | 0.015016 | yes |
| F833 | A paired SE, selective | .0140 (selective) | 0.013978 | yes |
| F833 | A paired SE and distance, original | .0199 (original, +1.48 SE) | 0.01992 / 1.47474 | no, text rounding |
| F833 | B distances | B original +2.08 SE, all joined -0.15 SE | 2.07697 / -0.145502 | yes |
| F833 | 10c share and matched interval | .925 against a matched running-text interval of .928-.966 | 0.925 / 0.928 / 0.966 | yes |

## T734 README and task row

| Source | Quantity | Logged | Replayed | Match |
|---|---|---|---|---|
| README | A GC original: R, SE, GC-ZL, paired SE, distance | 0.0783 , 0.0157 , +0.0294 , 0.0199 , +1.475 | 0.078285 / 0.015703 / 0.029377 / 0.01992 / 1.47474 | yes |
| README | A GC selective: R, SE, GC-ZL, paired SE, distance | 0.0628 , 0.0143 , +0.0139 , 0.0140 , +0.994 | 0.062805 / 0.014275 / 0.013896 / 0.013978 / 0.994125 | yes |
| README | A GC all: R, SE, GC-ZL, paired SE, distance | 0.0500 , 0.0184 , +0.0011 , 0.0150 , +0.074 | 0.050013 / 0.018374 / 0.001105 / 0.015016 / 0.073583 | yes |
| README | B GC original: R, SE, GC-ZL, paired SE, distance | 0.0690 , 0.0075 , +0.0196 , 0.0094 , +2.077 | 0.068965 / 0.007548 / 0.019582 / 0.009428 / 2.07697 | yes |
| README | B GC selective: R, SE, GC-ZL, paired SE, distance | 0.0577 , 0.0078 , +0.0083 , 0.0090 , +0.917 | 0.057678 / 0.007828 / 0.008295 / 0.009048 / 0.916802 | yes |
| README | B GC all: R, SE, GC-ZL, paired SE, distance | 0.0481 , 0.0068 , -0.0013 , 0.0087 , -0.146 | 0.048116 / 0.006848 / -0.001266 / 0.008704 / -0.145502 | yes |
| README | A ZL: R, SE | 0.0489 , 0.0133 | 0.048909 / 0.013337 | yes |
| README | B ZL: R, SE | 0.0494 , 0.0085 | 0.049382 / 0.008548 | yes |
| README | A headline | from 0.0783 to 0.0500 | 0.078285 / 0.050013 | yes |
| README | A all joined headline | below the 0.062 agreement line and 0.074 | 0.062 / 0.073583 | yes |
| README | Scored rows | All 44 scored | 44 | yes |
| README | Joined replicate of testable | 36 of the 40 testable rows | 36 / 40 | yes |
| README | Label closing share | stays at 0.925 | 0.925 | yes |
| README | Labels, original (T646 archive, not rerun) | 936 , 0.925 , 0.932 , 0.909 to 0.952 | 936 / 0.925 / 0.932 / 0.909 / 0.952 | yes |
| README | Labels, joined | 895 , 0.925 , 0.949 , 0.928 to 0.966 | 895 / 0.925 / 0.949 / 0.928 / 0.966 | yes |
| README | Latin planted z against bar | was 6.2, required to fall below 4.0 | 6.2 / 4 | yes |
| README | A glyphs removed by all joins | removed 65 readable glyphs | 65 | yes |
| README | B glyphs removed by all joins | and 104 in B | 104 | yes |
| T734 row | Premise: GC2a A and ZL | .078 against ZL's .049 | 0.078285 / 0.048909 | yes |

## Other claims

| Claim | Holds |
|---|---|
| Spacing explains 7b (verdict line) | yes |
| Joined T646 verdict stays in doubt | yes |
| Joined: 3 weaker, 4 untestable | yes |
| Row 10c now contradicts | yes |
| Row 7b now replicates | yes |
| Rows 2a, 2b, 4c untestable after their T327 control fails | yes |
| Four flagged T327 cells, three allowed | yes |
| T327 planted effects recovered in A and B | yes |
| Row 4a remains untestable | yes |
| Row 11a becomes testable and replicates | yes |
| 11a passes the five greedy filling controls | yes |
| Row 4f gets weaker | yes |
| All retained lines survive | yes |
| Selective joins lose no glyph | yes |
| Re-parsing creates no new compound glyph | yes |
| Each deliberate error exits nonzero | yes |

## Row 7b tables

Logged and replayed values are equal in every cell, so each is shown once.

`tables.md`, T369 samples:

| Section | Reading | Joins | Lines | Words | Glyphs | Retokenized |
|---|---|---|---|---|---|---|
| A | original | 0 | 1556 | 11221 | 45469 | 0 |
| A | all | 606 | 1556 | 10615 | 45404 | 0 |
| A | only | 162 | 1556 | 11059 | 45469 | 0 |
| B | original | 0 | 2465 | 24222 | 105442 | 0 |
| B | all | 1610 | 2465 | 22615 | 105338 | 0 |
| B | only | 636 | 2465 | 23586 | 105442 | 0 |

`tables.md`, Paired jackknife:

| Section | Reading | T369 | Mean | SE | Difference | Paired-SE | Distance |
|---|---|---|---|---|---|---|---|
| A | original | 0.078 | 0.078285 | 0.015703 | +0.029377 | 0.019920 | +1.4747 |
| A | all | 0.052 | 0.050013 | 0.018374 | +0.001105 | 0.015016 | +0.0736 |
| A | only | 0.065 | 0.062805 | 0.014275 | +0.013896 | 0.013978 | +0.9941 |
| B | original | 0.069 | 0.068965 | 0.007548 | +0.019582 | 0.009428 | +2.0770 |
| B | all | 0.048 | 0.048116 | 0.006848 | -0.001266 | 0.008704 | -0.1455 |
| B | only | 0.058 | 0.057678 | 0.007828 | +0.008295 | 0.009048 | +0.9168 |

`control.md`, Original ending link:

| Section | Reading | T369 | Mean | Min | Max | SE |
|---|---|---|---|---|---|---|
| A | ZL | 0.049 | 0.048909 | 0.047437 | 0.050611 | 0.013337 |
| A | GC2a | 0.078 | 0.078285 | 0.076617 | 0.080045 | 0.015703 |
| B | ZL | 0.048 | 0.049382 | 0.048808 | 0.050148 | 0.008548 |
| B | GC2a | 0.069 | 0.068965 | 0.068379 | 0.069403 | 0.007548 |

`control.md`, Original paired contrasts:

| Section | GC−ZL | SE | Distance |
|---|---|---|---|
| A | +0.029377 | +0.019920 | +1.474737 |
| B | +0.019582 | +0.009428 | +2.076970 |

## Panel rows

Replayed `panel.md`, equal to the logged one. The Original columns are read from T646's archive.

| Row | Original | Call | Joined | Call | Match |
|---|---|---|---|---|---|
| 1a | 2.17 vs 1.81 / 2.28 vs 1.83 | replicates | 2.63 vs 2.07 / 2.20 vs 1.72 | replicates | yes |
| 1b | a1b0 / a1b0 | weaker | a2b1 / a1b1 | replicates | yes |
| 1c | 0.074 / 0.117 | replicates | 0.072 / 0.114 | replicates | yes |
| 1d | 0.131, 0.128 / 0.171, 0.098 | replicates | 0.124, 0.123 / 0.168, 0.089 | replicates | yes |
| 1e | z 4.3, ratio 0.94 | replicates | z 4.3, ratio 0.94 | replicates | yes |
| 1f | 9 of 10 context-set (A a/o before closer: unclear) | weaker | 9 of 10 context-set (A ch/sh: unclear) | weaker | yes |
| 1g | 4 of 4 free | replicates | 4 of 4 free | replicates | yes |
| 1h | 0.162 (Q3 0.60) / 0.224 (Q3 0.70) | replicates | 0.159 (Q3 0.57) / 0.219 (Q3 0.74) | replicates | yes |
| 1i | -0.187 (z -27.1) / -0.183 (z -50.9) | replicates | -0.204 (z -30.9) / -0.191 (z -51.3) | replicates | yes |
| 2a | 40.0 / 123.9 | replicates | 30.8 / 89.9 | not testable | yes |
| 2b | 0.72 (z -7.0) / 0.73 (z -10.8) | replicates | 0.79 (z -6.0) / 0.84 (z -5.6) | not testable | yes |
| 3a | 6.5 vs 3.1 / 13.9 vs 6.2 | replicates | 5.5 vs 3.2 / 9.9 vs 4.9 | replicates | yes |
| 3b | 1.35 (0.89 to 2.41) / 1.44 (1.08 to 2.11) | replicates | 1.18 (0.62 to 2.46) / 1.20 (0.88 to 1.70) | replicates | yes |
| 4a | z -0.2, in-line median 22.9 | not testable | z -0.8, in-line median 19.6 | not testable | yes |
| 4b | z -0.22 | replicates | z -1.17 | replicates | yes |
| 4c | 0.48 (z -7.6) / 0.77 (z -5.4) | replicates | 0.48 (z -7.5) / 0.76 (z -5.3) | not testable | yes |
| 4d | z -2.8 | replicates | z -2.6 | replicates | yes |
| 4e | z -2.1, excess -0.0034 | replicates | z -0.6, excess -0.0008 | replicates | yes |
| 4f | +0.011 (-0.043 to +0.062) | replicates | +0.063 (+0.005 to +0.120) | weaker | yes |
| 5a | z 0.52 | replicates | z -0.00 | replicates | yes |
| 6a | peak +0.054, z 6.9, highest control +0.027 | replicates | peak +0.053, z 6.6, highest control +0.023 | replicates | yes |
| 6b | -0.0053 (-0.0177 to +0.0061), midpoint +0.0614 | replicates | -0.0021 (-0.0142 to +0.0087), midpoint +0.0588 | replicates | yes |
| 7a | 0.20, 0.11, 0.11 / 0.21, 0.08, 0.10; word-like / word-like | replicates | 0.17, 0.09, 0.10 / 0.18, 0.06, 0.10; word-like / word-like | replicates | yes |
| 7b | 0.078 agreement-like / 0.069 undecided | contradicts | 0.052 undecided / 0.048 copy-driven | replicates | yes |
| 7c | letter (1.34 vs 3.85) / letter (1.43 vs 3.35) | replicates | letter (1.16 vs 3.84) / letter (1.41 vs 3.41) | replicates | yes |
| 8a | +0.138, z 33.8 | replicates | +0.134, z 32.6 | replicates | yes |
| 8b | +0.082, z 16.1; r +0.92, z 8.2 | replicates | +0.085, z 16.2; r +0.92, z 8.2 | replicates | yes |
| 8c | +3.2%, p 0.0205 / -0.0%, p 0.96 | replicates | +3.8%, p 0.0095 / +0.1%, p 0.94 | replicates | yes |
| 9a | z 6.90 | replicates | z 6.67 | replicates | yes |
| 9b | z 4.96 | weaker | z 4.31 | weaker | yes |
| 9c | z 5.48 | replicates | z 5.81 | replicates | yes |
| 9d | z 11.9, O/E 1.18 | replicates | z 11.4, O/E 1.16 | replicates | yes |
| 9e | z 1.0, O/E 0.94 | replicates | z 0.5, O/E 0.95 | replicates | yes |
| 10a | 0.779 / 0.811 vs 0.580 | replicates | 0.766 / 0.804 vs 0.579 | replicates | yes |
| 10b | 0.0080 / 0.0085 vs 0.0139 | replicates | 0.0084 / 0.0093 vs 0.0139 | replicates | yes |
| 10c | 0.925 vs 0.909-0.952 | replicates | 0.925 vs 0.928-0.966 | contradicts | yes |
| 11a | greedy CI lower > 0 in 4/5 (needs 5/5) | not testable | -0.024 (-0.204 to +0.178), bar +0.306 | replicates | yes |
| 11b | +0.217 (+0.179 to +0.254), M +0.077 | replicates | +0.256 (+0.217 to +0.295), M +0.086 | replicates | yes |
| 11c | +0.054 (-0.019 to +0.130), bar +0.336 | replicates | +0.081 (-0.002 to +0.152), bar +0.313 | replicates | yes |
| 11d | +0.000 (-0.000 to +0.002), E_03 +0.016 | replicates | +0.000 (-0.000 to +0.002), E_03 +0.015 | replicates | yes |
| 11e | +0.003 (+0.000 to +0.011) of 307, bar 0.037 | replicates | +0.003 (+0.000 to +0.011) of 307, bar 0.043 | replicates | yes |
| 11f | +0.014 (-0.049 to +0.072), bar +0.087 | replicates | +0.011 (-0.051 to +0.070), bar +0.087 | replicates | yes |
| L1 | 38.6% / 44.1% | replicates | 35.8% / 34.3% | replicates | yes |
| L5 | 1.139 vs 1.416 / 1.093 vs 1.171 | replicates | 1.140 vs 1.420 / 1.096 vs 1.164 | replicates | yes |

## Files

Every table cell is also in [compare.csv](compare.csv). Hashes of all replayed files are in
[texts.sha256](replay/texts.sha256). `all/t327c/t327c.out` and `all/t383a/t383a.json` are over
100 kB and are not committed.

| File | `results/t734/` against `replay/` | Numbers | Differing | Replayed sha256 (16) |
|---|---|---:|---:|---|
| archive.md | identical | 4 | 0 | 071852b1d26c073c |
| control.md | identical | 26 | 0 | 72a34115e49582c5 |
| tables.md | identical | 67 | 0 | 47262772415e95d4 |
| panel.md | identical | 342 | 0 | 321b9340c69c7fa5 |
| t734.svg | differs in the footnote's host line only | | 0 | 1f106c8243dfc5a3 |
| all/item3/done | identical | | 0 | dc51b8c96c2d745d |
| all/item3/item3.out | identical | 5 | 0 | 04e22c1d205beac9 |
| all/t194/done | identical | | 0 | dc51b8c96c2d745d |
| all/t194/t194.out | identical | 10 | 0 | 430e44055799ac94 |
| all/t219/done | identical | | 0 | dc51b8c96c2d745d |
| all/t219/t219.out | identical | 52 | 0 | 50a8b01715be69fd |
| all/t225/done | identical | | 0 | dc51b8c96c2d745d |
| all/t225/t225.out | identical | 56 | 0 | 57ff08f1e11476bb |
| all/t326/done | identical | | 0 | dc51b8c96c2d745d |
| all/t326/t326.out | identical | 176 | 0 | c5abd53ef9bfb29b |
| all/t327/done | identical | | 0 | dc51b8c96c2d745d |
| all/t327/t327.out | identical | 2,165 | 0 | 03a237f6be86ef3c |
| all/t327c/done | identical | | 0 | dc51b8c96c2d745d |
| all/t327c/t327c.out | identical | 9,591 | 0 | 5f6d5f91b26d8ed3 |
| all/t330/done | identical | | 0 | dc51b8c96c2d745d |
| all/t330/t330.md | identical | 173 | 0 | acbf088e55f78a86 |
| all/t332/done | identical | | 0 | dc51b8c96c2d745d |
| all/t332/t332.out | identical | 27 | 0 | f6cba82d3a60a42f |
| all/t358/done | identical | | 0 | dc51b8c96c2d745d |
| all/t358/t358.md | identical | 115 | 0 | fef4838bdb2451a1 |
| all/t367/done | identical | | 0 | dc51b8c96c2d745d |
| all/t367/t367.out | identical | 192 | 0 | 79e1670341b58742 |
| all/t369/done | identical | | 0 | dc51b8c96c2d745d |
| all/t369/t369.out | identical | 85 | 0 | 8b997c68cd5f576e |
| all/t375/done | identical | | 0 | dc51b8c96c2d745d |
| all/t375/t375.md | identical | 148 | 0 | f3233f4b79468a85 |
| all/t377/done | identical | | 0 | dc51b8c96c2d745d |
| all/t377/t377.md | identical | 108 | 0 | 5b26b753f8e1bad9 |
| all/t380/done | identical | | 0 | dc51b8c96c2d745d |
| all/t380/t380.md | identical | 51 | 0 | 578596dd6c56a4d8 |
| all/t383a/done | identical | | 0 | dc51b8c96c2d745d |
| all/t383a/t383a.json | identical | 6,834 | 0 | e02e986fb5fcb82e |
| all/t383a/t383a.md | identical | 488 | 0 | 811b28eadb4d2a1b |
| all/t384b/done | identical | | 0 | dc51b8c96c2d745d |
| all/t384b/t384b.md | identical | 58 | 0 | 483681c4b91490b6 |
| all/t386/done | identical | | 0 | dc51b8c96c2d745d |
| all/t386/t386.md | identical | 62 | 0 | 90b8e185a14336bd |
| all/t391/done | identical | | 0 | dc51b8c96c2d745d |
| all/t391/t391.md | identical | 165 | 0 | 55d924daa5fe619c |
| all/t395/done | identical | | 0 | dc51b8c96c2d745d |
| all/t395/t395.md | identical | 119 | 0 | feb68dff40c5cc27 |
| all/t402/done | identical | | 0 | dc51b8c96c2d745d |
| all/t402/t402.md | identical | 40 | 0 | 2ff7aa7afc2f1b11 |
| all/t403/done | identical | | 0 | dc51b8c96c2d745d |
| all/t403/t403.md | identical | 72 | 0 | 6ae3b4b925056c19 |
| all/t404/done | identical | | 0 | dc51b8c96c2d745d |
| all/t404/t404.md | identical | 42 | 0 | a6154bd1cc142409 |
| all/t407/done | identical | | 0 | dc51b8c96c2d745d |
| all/t407/t407.md | identical | 52 | 0 | 79167c94efbb2346 |
| all/t409/done | identical | | 0 | dc51b8c96c2d745d |
| all/t409/t409.md | identical | 69 | 0 | 6cd6ebe330cac617 |
| all/t412b/done | identical | | 0 | dc51b8c96c2d745d |
| all/t412b/t412b.md | identical | 261 | 0 | 0dd0bb3d95481604 |
| all/t412c/done | identical | | 0 | dc51b8c96c2d745d |
| all/t412c/t412c.md | identical | 74 | 0 | 32ea2efb2a58b1e0 |
| all/t412d/done | identical | | 0 | dc51b8c96c2d745d |
| all/t412d/t412d.md | identical | 614 | 0 | 99f3ba50cab547a5 |
| all/t419b/done | identical | | 0 | dc51b8c96c2d745d |
| all/t419b/t419b.md | differs in two no-class control cells (hash seed) | 206 | 2 | 385b46a340f30fce |
| all/t419d/done | identical | | 0 | dc51b8c96c2d745d |
| all/t419d/t419d.md | identical | 145 | 0 | 2e7dba887fdb7b3f |
| all/t434a/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434a/t434a.md | identical | 260 | 0 | 7d94907aa095d576 |
| all/t434b/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434b/t434b.md | identical | 318 | 0 | 0c31eb6bb95011b6 |
| all/t434g/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434g/t434g.md | identical | 205 | 0 | 597a39098657a489 |
| all/t434i/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434i/t434i.md | identical | 117 | 0 | c67cdd10cb480c42 |
| all/t434k/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434k/t434k.md | identical | 155 | 0 | 5e35b52e8cd48a05 |
| all/t434l/done | identical | | 0 | dc51b8c96c2d745d |
| all/t434l/t434l.md | identical | 126 | 0 | d8ca21f7134fd08a |
| all/t611/done | identical | | 0 | dc51b8c96c2d745d |
| all/t611/t611.out | identical | 1,491 | 0 | 0b8939a64f37f094 |
| all/t630/controls.json | identical | | 0 | e71431a691f937b9 |
| all/t630/done | identical | | 0 | dc51b8c96c2d745d |
| all/t630/t630.md | identical | 177 | 0 | 4f4227176bf5ae5e |

## Commands and exit codes

`scripts/t1212_run.sh` ran the [planned commands](plan.md). Times are wall seconds.

| Step | Exit | Seconds |
|---|---:|---:|
| archive | 0 | 0 |
| rows | 1 | 12 |
| control | 0 | 72 |
| tables | 0 | 141 |
| mutate-chain | 1 | 0 |
| mutate-mask | 1 | 0 |
| mutate-pair | 1 | 1 |
| mutate-edge | 1 | 0 |
| mutate-archive-control | 1 | 0 |
| rows | 1 | 812 |
| panel | 1 | 0 |
| mutate-panel-archive | 1 | 0 |
| mutate-panel-control | 1 | 0 |
| graph | 0 | 0 |
| rows | 0 | 112 |
| panel | 0 | 0 |
| mutate-panel-archive | 1 | 0 |
| mutate-panel-control | 1 | 1 |
| graph | 0 | 0 |

```sh
scripts/t1212_run.sh setup     # exit 0
scripts/t1212_dl.sh            # exit 0
scripts/t1212_run.sh joined    # with rows, two processes
scripts/t1212_run.sh rows
scripts/t1212_run.sh after

# diagnosis, exit 0: full-precision distances; its tables equal tables.md and are not kept
cd results/t1212/tree
nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B \
    ../../../scripts/t1212_distance.py ~/Source/voynich-research \
    ~/Source/voynich-log/dl/bible-corpus/bibles scripts ../dl > ../distance.md 2> ../distance.txt
cd ../../..

scripts/t1212_t419b_seeds.sh > results/t1212/t419b_seeds.txt   # diagnosis, exit 0
python3.14 -I -B scripts/t1212_compare.py
```

Two path fixes, both for data missing on this machine. No old script was patched, and no
solver was called.

- `dl/bible` lacks `Korean.xml`. The first `rows` run exited 1 at t395. The wrapper then passed
  the 108-file `dl/bible-corpus/bibles`, and every job ran again
  ([amendment](plan.md#amendment-bible-folder)).
- `dl/gaskell/gib` is absent. The second `rows` run exited 1 at t402, so the first `after` run
  had incomplete rows. `scripts/t1212_dl.sh` fetched the samples at their recorded hash, and
  the remaining jobs and `after` ran again ([amendment](plan.md#amendment-gibberish-samples)).

No T734 finding rests on a drift rho or p.
