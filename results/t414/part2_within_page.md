# T414 part 2: within-page null for T219, T225 and T367

Whole-text rows are the old null (unchanged functions); page rows shuffle partners only among pairs of the same page (`t414_p12.pair_excess_page`, `excess_mi_page`). Same samples and seeds otherwise. Controls rebuilt in each variant.

## T219

| Variant | Null | A first off / both off | B first off / both off | both − first (A / B; bar +.30) | Latin both off (bar ≤ 1.1) | Rule |
|---|---|---:|---:|---:|---:|---|
| ZL | whole | 2.11 / 2.96 | 1.83 / 2.37 | +0.85 / +0.54 | -0.16 | pass |
| ZL | page | 1.74 / 2.72 | 1.87 / 2.52 | +0.98 / +0.64 | -0.18 | pass |
| IT2a | whole | 2.01 / 2.67 | 1.85 / 2.28 | +0.65 / +0.43 | -0.19 | pass |
| IT2a | page | 1.62 / 2.28 | 1.91 / 2.48 | +0.66 / +0.57 | -0.19 | pass |
| ZL-join | whole | 2.29 / 3.10 | 1.88 / 2.38 | +0.82 / +0.50 | -0.10 | pass |
| ZL-join | page | 1.87 / 2.59 | 1.93 / 2.58 | +0.71 / +0.66 | -0.18 | pass |

Whole-word link (bits, the T219 denominator):

| Variant | A whole / page | B whole / page | Latin whole / page |
|---|---:|---:|---:|
| ZL | 0.057 / 0.038 | 0.078 / 0.064 | 0.111 / 0.107 |
| IT2a | 0.052 / 0.033 | 0.076 / 0.062 | 0.108 / 0.104 |
| ZL-join | 0.048 / 0.035 | 0.058 / 0.047 | 0.111 / 0.107 |

## T225

| Variant | Null | Controls: model 4 / Latin best | A best (bits) | B best (bits) | Rule |
|---|---|---|---|---|---|
| ZL | whole | a1b0 / a0b0 | a2b1 0.142 (next a1b1 0.141) | a1b1 0.239 (next a1b0 0.235) | pass |
| ZL | page | a1b0 / a0b0 | a2b1 0.080 (next a1b1 0.075) | a1b1 0.215 (next a1b0 0.200) | pass |
| IT2a | whole | a1b0 / a0b0 | a2b1 0.125 (next a1b1 0.117) | a1b1 0.240 (next a1b0 0.233) | pass |
| IT2a | page | a1b0 / a0b0 | a2b1 0.054 (next a0b1 0.053) | a1b1 0.210 (next a1b0 0.198) | pass |
| ZL-join | whole | a1b0 / a0b0 | a1b1 0.138 (next a2b1 0.128) | a1b1 0.186 (next a1b0 0.182) | pass |
| ZL-join | page | a1b0 / a0b0 | a1b1 0.067 (next a1b2 0.060) | a1b1 0.161 (next a1b0 0.153) | pass |

Full grids under the within-page null (bits):

| Variant | Text | a0b0 | a0b1 | a0b2 | a1b0 | a1b1 | a1b2 | a2b0 | a2b1 | a2b2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | A | +0.058 | +0.064 | +0.059 | +0.067 | +0.075 | +0.070 | +0.068 | +0.080 | +0.037 |
| ZL | B | +0.156 | +0.185 | +0.181 | +0.200 | +0.215 | +0.158 | +0.141 | +0.134 | +0.071 |
| ZL | Latin | +0.344 | +0.321 | +0.137 | +0.312 | +0.126 | -0.022 | +0.144 | +0.004 | -0.060 |
| ZL | Model 4 | +0.192 | +0.172 | +0.090 | +0.395 | +0.275 | +0.088 | +0.175 | +0.070 | -0.021 |
| IT2a | A | +0.045 | +0.053 | +0.029 | +0.053 | +0.040 | +0.034 | +0.051 | +0.054 | +0.025 |
| IT2a | B | +0.139 | +0.175 | +0.170 | +0.198 | +0.210 | +0.144 | +0.140 | +0.140 | +0.080 |
| IT2a | Latin | +0.357 | +0.335 | +0.159 | +0.329 | +0.144 | -0.011 | +0.168 | +0.021 | -0.056 |
| IT2a | Model 4 | +0.200 | +0.178 | +0.084 | +0.407 | +0.292 | +0.090 | +0.170 | +0.067 | -0.021 |
| ZL-join | A | +0.041 | +0.044 | +0.050 | +0.053 | +0.067 | +0.060 | +0.049 | +0.053 | +0.035 |
| ZL-join | B | +0.109 | +0.130 | +0.136 | +0.153 | +0.161 | +0.126 | +0.114 | +0.116 | +0.075 |
| ZL-join | Latin | +0.347 | +0.322 | +0.155 | +0.322 | +0.138 | -0.011 | +0.158 | +0.013 | -0.064 |
| ZL-join | Model 4 | +0.186 | +0.177 | +0.110 | +0.402 | +0.324 | +0.147 | +0.197 | +0.117 | +0.016 |

## T367

| Variant | Null | A | B | Rule |
|---|---|---|---|---|
| ZL | whole | 0.18 (0.06–0.36) / 0.09 (0.05–0.34) / 0.11 (0.07–0.51): word-like | 0.18 (0.05–0.28) / 0.06 (0.05–0.26) / 0.09 (0.06–0.41): word-like | pass |
| ZL | page | 0.18 (0.06–0.36) / 0.07 (0.05–0.33) / 0.09 (0.07–0.49): word-like | 0.18 (0.05–0.28) / 0.05 (0.05–0.26) / 0.08 (0.05–0.41): word-like | pass |
| IT2a | whole | 0.17 (0.06–0.38) / 0.09 (0.06–0.35) / 0.11 (0.07–0.50): word-like | 0.18 (0.05–0.28) / 0.06 (0.05–0.26) / 0.11 (0.06–0.41): word-like | pass |
| IT2a | page | 0.16 (0.06–0.37) / 0.06 (0.06–0.34) / 0.07 (0.06–0.49): word-like | 0.18 (0.05–0.28) / 0.05 (0.05–0.26) / 0.10 (0.06–0.40): word-like | pass |
| ZL-join | whole | 0.13 (0.06–0.39) / 0.08 (0.05–0.35) / 0.09 (0.07–0.51): word-like | 0.20 (0.05–0.28) / 0.08 (0.05–0.26) / 0.10 (0.06–0.38): word-like | pass |
| ZL-join | page | 0.12 (0.06–0.38) / 0.06 (0.05–0.34) / 0.06 (0.07–0.50): undecided | 0.19 (0.05–0.28) / 0.07 (0.05–0.26) / 0.09 (0.06–0.38): word-like | FAIL |
