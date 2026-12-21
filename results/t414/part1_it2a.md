# T414 part 1: items 1, 3, 5 and 7 on IT2a (and ZL with uncertain spaces joined)

Original tests, original seeds and thresholds, whole-text nulls as before. ZL rows reproduce the logged results exactly. ZL-join is a robustness row and does not enter the verdict. Rule: `RULE.md`.

## Item 1: T219 (ratio of cut-word to whole-word link) and T225 (best core)

| Variant | Null | A first off / both off | B first off / both off | both − first (A / B; bar +.30) | Latin both off (bar ≤ 1.1) | T219 rule |
|---|---|---:|---:|---:|---:|---|
| ZL | whole | 2.11 / 2.96 | 1.83 / 2.37 | +0.85 / +0.54 | -0.16 | pass |
| IT2a | whole | 2.01 / 2.67 | 1.85 / 2.28 | +0.65 / +0.43 | -0.19 | pass |
| ZL-join | whole | 2.29 / 3.10 | 1.88 / 2.38 | +0.82 / +0.50 | -0.10 | pass |

| Variant | Null | Controls: model 4 / Latin best (want a1b0 / a0b0) | A best (bits) | B best (bits) | T225 rule (best a ≥ 1, b ≥ 1 in A and B) |
|---|---|---|---|---|---|
| ZL | whole | a1b0 / a0b0 | a2b1 0.142 (next a1b1 0.141) | a1b1 0.239 (next a1b0 0.235) | pass |
| IT2a | whole | a1b0 / a0b0 | a2b1 0.125 (next a1b1 0.117) | a1b1 0.240 (next a1b0 0.233) | pass |
| ZL-join | whole | a1b0 / a0b0 | a1b1 0.138 (next a2b1 0.128) | a1b1 0.186 (next a1b0 0.182) | pass |

## Item 3: T335 direction statistics (z, conditional MI against T335's null)

No rule of its own for the Voynich (T388 1.1), so not applicable. Exploratory comparison: T335's left-to-right model (fit on ZL) gave A 5.93 / 1.65 / 2.12, B 12.36 / 3.65 / 3.37; T334's content-first model gave end -> core 9.9 (A) / 28.4 (B).

| Variant | A: end -> F given rest | A: end -> rest given F | A: end -> core given F | B: end -> F given rest | B: end -> rest given F | B: end -> core given F |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 6.04 | 3.03 | 2.61 | 11.79 | 5.12 | 5.70 |
| IT2a | 5.76 | 2.78 | 3.27 | 11.12 | 4.42 | 5.47 |
| ZL-join | 4.61 | 2.26 | 2.75 | 8.98 | 3.86 | 5.12 |

## Item 5: T326 opening glyph as a line key (opening -> words 3-5)

| Variant | Planted key z A / B (≥ 3) | Negatives at z ≥ 3 (≤ 1 of 6) | Voynich z A / B | Voynich combined z (no message if < 3) | Rule |
|---|---:|---:|---:|---:|---|
| ZL | 25.95 / 29.62 | 0 | 0.36 / 1.08 | 1.02 | pass (refuted (no message)) |
| IT2a | 24.63 / 32.46 | 0 | -0.15 / 0.39 | 0.17 | pass (refuted (no message)) |
| ZL-join | 24.40 / 30.94 | 0 | -0.05 / 0.82 | 0.55 | pass (refuted (no message)) |

Context rows (not in the rule):

| Variant | Test | z A | z B | combined |
|---|---|---:|---:|---:|
| ZL | Voynich: opening -> words 6-8 | -0.12 | 0.20 | 0.06 |
| ZL | Voynich: word 2 -> words 4-6 | 2.34 | 3.94 | 4.45 |
| IT2a | Voynich: opening -> words 6-8 | 1.61 | 0.68 | 1.62 |
| IT2a | Voynich: word 2 -> words 4-6 | 0.57 | 2.98 | 2.51 |
| ZL-join | Voynich: opening -> words 6-8 | 0.34 | -0.49 | -0.11 |
| ZL-join | Voynich: word 2 -> words 4-6 | 0.26 | 1.22 | 1.05 |

## Item 7: T367 word profile (R end-start / R end-end / R start-start, natural range widened 1.5x in brackets)

| Variant | Null | A | B | Rule (word-like in A and B) |
|---|---|---|---|---|
| ZL | whole | 0.185 (0.060–0.36) / 0.088 (0.055–0.34) / 0.114 (0.070–0.51): word-like | 0.180 (0.050–0.28) / 0.064 (0.047–0.26) / 0.090 (0.056–0.41): word-like | pass |
| IT2a | whole | 0.173 (0.057–0.38) / 0.086 (0.059–0.35) / 0.106 (0.065–0.50): word-like | 0.184 (0.050–0.28) / 0.064 (0.049–0.26) / 0.105 (0.057–0.41): word-like | pass |
| ZL-join | whole | 0.131 (0.062–0.39) / 0.083 (0.054–0.35) / 0.094 (0.069–0.51): word-like | 0.198 (0.052–0.28) / 0.081 (0.047–0.26) / 0.103 (0.056–0.38): word-like | pass |
