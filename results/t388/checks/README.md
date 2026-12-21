# T388 sizing checks (exploratory)

Two cheap checks run to rank gaps in `methods_review.md`. Neither is a finding; rules were not fixed before the runs. ZL paragraph text, from `/Users/nathan/Source/voynich-research` at 816e49d8.

`nice -n 10 python3 -I -B results/t388/checks/<script> . <dl>/bible <log>/scripts <dl>`

## c1: T225 core grid under a within-page null

| Text | Null | a0 b0 | a0 b1 | a1 b0 | a1 b1 | a2 b1 | Best |
|---|---|---:|---:|---:|---:|---:|---|
| Latin poured (B layout) | whole text (T225) | +.353 | +.330 | +.321 | +.136 | +.020 | a0 b0 |
| Latin poured (B layout) | within page | +.344 | +.321 | +.312 | +.126 | +.004 | a0 b0 |
| Voynich A | whole text (T225) | +.079 | +.106 | +.118 | +.141 | +.142 | a2 b1 |
| Voynich A | within page | +.058 | +.064 | +.067 | +.075 | +.080 | a2 b1 |
| Voynich B | whole text (T225) | +.186 | +.208 | +.235 | +.239 | +.174 | a1 b1 |
| Voynich B | within page | +.156 | +.185 | +.200 | +.215 | +.141 | a1 b1 |

The whole-text rows reproduce T225 exactly. Within page, the pick holds, but A's excess falls by about 45% (.142 → .080). Page-level vocabulary drift is about half of A's core-pair link. The cells that decide the pick differ by .005–.02 bits, and there is no interval on them.

## c2: in-line junction under a position-matched null

| Text | Pairs | MI (bits) | Null 1 (T327: own line, place class) excess / z | Null 2 (same page, line class, tenth of line) excess / z |
|---|---:|---:|---:|---:|
| Voynich A | 9,637 | .166 | +.099 / 35.3 | +.123 / 55.3 |
| Pliny poured (A) | 9,637 | .060 | +.025 / 12.4 | +.032 / 16.4 |
| Voynich B | 20,530 | .261 | +.209 / 108.3 | +.242 / 186.9 |
| Pliny poured (B) | 20,530 | .045 | +.024 / 20.6 | +.031 / 33.5 |

Keeping each right-hand word's place in the line does not remove the junction; it grows. Feaster's (2022) position-in-line account of word-break pairs does not explain it. In bits, the Voynich junction is 4x (A) and 9x (B) Pliny's at equal pair counts. STRUCTURE.md's "2–3x Latin" comes from a ratio of z values.
