# T746 · The long-final excess is larger than the long-middle one, though long lines carry a small excess everywhere

[Plan](plan.md) · [Tables](tables.md) · [Gate ZL](gate_ZL.json), [Gate GC](gate_GC.json)

**Final-specific by the fixed rule, with a caveat.** Long final lines carry more marks per gap than long middle lines in both readings: the paired difference is 0.369 [0.070, 0.669] in ZL and 0.327 [0.095, 0.593] in GC, both intervals above 0. But long middle lines are not at 1 either: 1.078 [1.043, 1.114] in ZL and 1.107 [1.063, 1.155] in GC, and long first lines are at 1.136 and 1.095. So the excess is not confined to final lines. It is larger there (about 1.4 against 1.1).

The gate passed at the threshold: raising long final lines' rate by 1.3 was detected in 16 of 20 ZL copies (need 16) and 17 of 20 GC copies; unraised copies were detected in 0 of 20 in each. The ZL test is only just testable.

| Group | Reading | Marks | Expected | Ratio (95% page interval) |
|---|---|---:|---:|---|
| Long final | ZL | 90 | 62.2 | 1.447 [1.154, 1.738] |
| Long final | GC | 133 | 92.8 | 1.434 [1.230, 1.687] |
| Long middle | ZL | 1438 | 1334.0 | 1.078 [1.043, 1.114] |
| Long middle | GC | 1190 | 1075.1 | 1.107 [1.063, 1.155] |
| Long first | ZL | 398 | 350.4 | 1.136 [1.048, 1.227] |
| Long first | GC | 409 | 373.6 | 1.095 [1.015, 1.180] |

| Comparison | Reading | Difference | Low | High |
|---|---|---:|---:|---:|
| Final minus middle | ZL | 0.369 | 0.070 | 0.669 |
| Final minus middle | GC | 0.327 | 0.095 | 0.593 |
| Final minus first | ZL | 0.311 | 0.015 | 0.612 |
| Final minus first | GC | 0.339 | 0.105 | 0.614 |

![Final minus comparison ratios](t746.svg)

- **Sections:** the difference is above 0 in A for ZL only (0.625 [0.119, 1.119]; GC 0.427 [-0.176, 1.027]) and in B for GC only (0.293 [0.034, 0.600]; ZL 0.169 [-0.208, 0.548]). Neither section carries both readings.
- **Position in the line:** marks on long middle lines sit later than the exchange predicts in ZL (mean relative position 0.546 against 0.500, excess 0.046 [0.030, 0.060]) and not in GC (0.009 [-0.011, 0.031]). Long final lines show no shift in either reading, but their intervals are wide (ZL -0.021 [-0.089, 0.045]).
- **Length effect:** the page exchange does not condition on line length. Long lines at +8% to +14% in both readings mean short lines must sit below 1, so some of the excess is a length effect that precedes the final-line effect.
