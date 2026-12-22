## T419b: paradigms: does the body fix the closer, and do bodies share closer classes?

Bodies with >= 20 tokens. R = excess I(closer; body) / H(closer), within-page null. Q_k = excess I(k classes; closer) / excess I(body; closer). Natural texts poured into the same lines.

| Text | Tokens | Bodies | Closers | H (bits) | R | Q3 | Q2 / Q4 / Q5 | Breadth (obs / shuffled) | Next first glyph, given body (bits, z) | Previous last glyph, given body | Page, given body |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|---|
| Latin in ZL A lines | 6522 | 73 | 124 | 5.61 | 0.470 | 0.43 | 0.30 / 0.53 / 0.60 | 0.26 | +0.086 (14.9) | +0.186 (32.1) | +0.117 (19.3) |
| Italian in ZL A lines | 7502 | 82 | 73 | 3.80 | 0.473 | 0.46 | 0.30 / 0.58 / 0.66 | 0.25 | +0.215 (42.7) | +0.088 (22.2) | +0.133 (21.0) |
| German in ZL A lines | 8335 | 63 | 204 | 5.67 | 0.430 | 0.44 | 0.27 / 0.53 / 0.61 | 0.27 | +0.199 (36.1) | +0.185 (37.0) | +0.194 (37.4) |
| Voynich ZL A | 7553 | 72 | 41 | 3.42 | 0.160 | 0.59 | 0.40 / 0.78 / 0.85 | 0.71 | +0.089 (18.3) | +0.068 (17.8) | +0.090 (12.0) |
| Voynich IT A | 7360 | 72 | 41 | 3.38 | 0.154 | 0.58 | 0.41 / 0.73 / 0.82 | 0.73 | +0.078 (14.3) | +0.050 (10.2) | +0.096 (15.0) |
| Latin in ZL B lines | 14405 | 141 | 150 | 5.77 | 0.498 | 0.39 | 0.26 / 0.49 / 0.54 | 0.24 | +0.088 (21.8) | +0.207 (67.9) | +0.145 (33.9) |
| Italian in ZL B lines | 16814 | 146 | 92 | 3.74 | 0.494 | 0.46 | 0.28 / 0.56 / 0.66 | 0.24 | +0.218 (74.7) | +0.127 (48.2) | +0.136 (37.3) |
| German in ZL B lines | 18536 | 121 | 293 | 5.81 | 0.459 | 0.41 | 0.26 / 0.48 / 0.57 | 0.24 | +0.208 (56.4) | +0.222 (55.2) | +0.198 (48.0) |
| Voynich ZL B | 17231 | 141 | 44 | 3.06 | 0.218 | 0.74 | 0.60 / 0.81 / 0.88 | 0.61 | +0.144 (45.1) | +0.067 (26.2) | +0.105 (22.0) |
| Voynich IT B | 16943 | 142 | 44 | 3.01 | 0.216 | 0.76 | 0.64 / 0.84 / 0.87 | 0.63 | +0.131 (36.5) | +0.045 (18.8) | +0.107 (21.3) |
| Timm generator (descriptive) | 8117 | 79 | 25 | 3.58 | 0.231 | 0.75 | 0.46 / 0.80 / 0.85 | 0.68 | +0.018 (3.6) | +0.027 (5.9) | +0.157 (27.5) |
| Naibbe cipher (descriptive) | 27785 | 268 | 33 | 3.25 | 0.270 | 0.57 | 0.46 / 0.63 / 0.68 | 0.78 | +0.023 (11.0) | +0.014 (10.0) | +0.000 (0.1) |

### Controls (Latin in each layout's ZL lines)

| Layout | Free plant R | Half plant R | Class plant Q3 | No-class plant Q3 (max of 3) | Lowest natural R | Lowest natural Q3 | Pass |
|---|---:|---:|---:|---:|---:|---:|---|
| A | -0.000 | 0.152 | 1.23 | 0.39 | 0.430 | 0.43 | pass |
| B | 0.000 | 0.161 | 1.22 | 0.35 | 0.459 | 0.39 | pass |

Verdict: A: partly set by the body; declension-like classes; B: partly set by the body; declension-like classes.
