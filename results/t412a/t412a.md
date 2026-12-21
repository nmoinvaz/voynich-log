## T412a: is line-initial y another glyph's line-start form?

Non-first paragraph lines with 3+ words; target = rests of line-initial words; candidates = mid-line prefixes with >= 250 tokens, subsampled to equal size; 400 page-bootstrap reps; win share = share of reps a candidate predicts the target rests best (identity = the target's own prefix mid-line).

### Controls

| Text | Target | Target words | Win shares (top 3) | Identity minus best other, mean (95%) | Control |
|---|---|---:|---|---|---|
| Latin A, planted d -> s (rate 1.00) | s | 190 | d 0.57, identity 0.43, e 0.00 | -0.034 (-0.379 to +0.241) | FAIL |
| Latin A, no plant | e | 195 | identity 1.00, v 0.00, t 0.00 | +3.070 (+2.702 to +3.619) | pass |
| Latin A, no plant | a | 119 | identity 1.00, e 0.00, v 0.00 | +1.844 (+1.524 to +2.182) | pass |
| Latin A, no plant | s | 112 | identity 1.00, e 0.00, v 0.00 | +1.147 (+0.876 to +1.432) | pass |
| Latin A, no plant | i | 102 | identity 1.00, e 0.00, v 0.00 | +2.083 (+1.693 to +2.564) | pass |
| Latin B, planted d -> s (rate 1.00) | s | 278 | d 0.99, identity 0.01, h 0.00 | -0.317 (-0.567 to -0.061) | pass |
| Latin B, no plant | e | 314 | identity 1.00, h 0.00, i 0.00 | +1.177 (+1.000 to +1.330) | pass |
| Latin B, no plant | i | 182 | identity 1.00, h 0.00, c 0.00 | +2.390 (+2.049 to +2.929) | pass |
| Latin B, no plant | a | 176 | identity 1.00, h 0.00, i 0.00 | +1.623 (+1.328 to +1.932) | pass |
| Latin B, no plant | s | 142 | identity 1.00, h 0.00, i 0.00 | +0.973 (+0.727 to +1.227) | pass |
| Latin B, no plant | p | 138 | identity 1.00, h 0.00, i 0.00 | +1.085 (+0.885 to +1.288) | pass |
| Latin B, no plant | d | 136 | identity 1.00, h 0.00, i 0.00 | +1.490 (+1.215 to +1.769) | pass |
| Latin B, no plant | m | 131 | identity 1.00, h 0.00, i 0.00 | +1.178 (+0.932 to +1.422) | pass |
| Latin B, no plant | t | 111 | identity 1.00, h 0.00, i 0.00 | +1.337 (+1.049 to +1.627) | pass |
| Latin B, no plant | c | 101 | identity 1.00, h 0.00, i 0.00 | +1.162 (+0.891 to +1.467) | pass |
| German A, planted d -> m (rate 0.54) | m | 171 | d 1.00, u 0.00, e 0.00 | -1.459 (-1.967 to -0.972) | pass |
| German A, no plant | u | 211 | identity 1.00, e 0.00, a 0.00 | +3.927 (+3.613 to +4.232) | pass |
| German A, no plant | d | 207 | identity 1.00, u 0.00, e 0.00 | +2.484 (+2.231 to +2.742) | pass |
| German A, no plant | s | 131 | identity 1.00, u 0.00, e 0.00 | +1.499 (+1.234 to +1.743) | pass |
| German A, no plant | a | 109 | identity 1.00, u 0.00, e 0.00 | +2.127 (+1.754 to +2.479) | pass |
| German B, planted d -> m (rate 0.54) | m | 236 | d 1.00, u 0.00, a 0.00 | -1.323 (-1.713 to -0.887) | pass |
| German B, no plant | d | 293 | identity 1.00, u 0.00, a 0.00 | +2.510 (+2.284 to +2.729) | pass |
| German B, no plant | u | 289 | identity 1.00, a 0.00, e 0.00 | +3.630 (+3.339 to +3.947) | pass |
| German B, no plant | s | 226 | identity 1.00, u 0.00, a 0.00 | +1.274 (+1.066 to +1.504) | pass |
| German B, no plant | i | 174 | identity 1.00, u 0.00, a 0.00 | +2.714 (+2.427 to +3.006) | pass |
| German B, no plant | a | 132 | identity 1.00, u 0.00, e 0.00 | +2.305 (+2.018 to +2.623) | pass |
| German B, no plant | h | 121 | identity 1.00, u 0.00, a 0.00 | +1.902 (+1.623 to +2.167) | pass |
| German B, no plant | e | 109 | identity 1.00, u 0.00, a 0.00 | +2.835 (+2.478 to +3.221) | pass |
| German B, no plant | g | 101 | identity 1.00, u 0.00, a 0.00 | +1.642 (+1.357 to +1.951) | pass |

Positive control: FAIL. Negative control: pass.

### Voynich (NOT SCORED: control failed; exploratory only)

| Text | Target | Target words | Win shares (top 4) | Identity minus best other, mean (95%) | Reading |
|---|---|---:|---|---|---|
| ZL A | y | 211 | identity 0.60, k 0.38, qo 0.02, o 0.00 | +0.014 (-0.221 to +0.182) | mixed |
| ZL A | d (exploratory) | 228 | identity 1.00, o 0.00, k 0.00, ch 0.00 | +0.467 (+0.259 to +0.689) | itself |
| ZL B | y | 293 | l 0.55, identity 0.45, a 0.00, ch 0.00 | -0.011 (-0.180 to +0.185) | mixed |
| ZL B | d (exploratory) | 363 | identity 0.79, k 0.21, a 0.00, y 0.00 | +0.057 (-0.068 to +0.200) | mixed |
| IT A | y | 204 | identity 0.64, k 0.34, qo 0.02, o 0.00 | +0.018 (-0.236 to +0.183) | mixed |
| IT A | d (exploratory) | 226 | identity 1.00, o 0.00, k 0.00, ch 0.00 | +0.387 (+0.181 to +0.590) | itself |
| IT B | y | 317 | l 0.64, identity 0.36, a 0.00, ch 0.00 | -0.030 (-0.193 to +0.128) | mixed |
| IT B | d (exploratory) | 364 | identity 0.90, k 0.10, a 0.00, y 0.00 | +0.106 (-0.068 to +0.260) | mixed |

Verdict: control-failed.
