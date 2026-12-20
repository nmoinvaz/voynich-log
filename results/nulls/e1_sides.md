## E1 (exploratory): which junction side carries the class shift?

Per mid-line token: Lambda_L = ln P(x)/P(x|F(t)) (left edge unlinked), Lambda_B = ln P(y|x)/P(y) (bridge linked), Lambda_R = ln P(y)/P(y|L(t)) (right edge unlinked). Cell: z of the class's summed shift over matched non-class tokens (200 within-stratum permutations), mean shift in nats per token.

| Layout | Text | Class | Matching | Class tokens | Left unlinked z (shift) | Bridge linked z (shift) | Right unlinked z (shift) |
|---|---|---|---|---:|---:|---:|---:|
| A | voynich | C3 hapax | F,L | 1209 | 1.7 (+0.035) | 0.2 (+0.004) | 3.3 (+0.060) |
| A | voynich | C3 hapax | F,L,page | 762 | 2.0 (+0.037) | -0.5 (-0.015) | 2.0 (+0.046) |
| A | voynich | C5 long | F,L | 497 | -0.5 (-0.008) | 2.4 (+0.059) | 1.1 (+0.027) |
| A | voynich | C5 long | F,L,page | 315 | -0.5 (-0.020) | 1.9 (+0.065) | 0.8 (+0.015) |
| A | voynich | C6 rare glyph | F,L | 138 | 1.1 (+0.037) | 2.0 (+0.094) | 0.9 (+0.031) |
| A | voynich | C6 rare glyph | F,L,page | 111 | 2.3 (+0.084) | 1.6 (+0.102) | 1.6 (+0.065) |
| A | voynich | C1 one glyph | F,L | 392 | -1.6 (-0.286) | -1.0 (-0.146) | -2.0 (-0.292) |
| A | voynich | C1 one glyph | F,L,page | 87 | -1.8 (-0.174) | -0.6 (-0.076) | -0.4 (-0.053) |
| A | voynich+gibberish 3% s61 | C3 hapax | F,L | 1445 | 3.2 (+0.067) | 1.5 (+0.022) | 4.1 (+0.061) |
| A | voynich+gibberish 3% s61 | C3 hapax | F,L,page | 866 | 4.2 (+0.073) | 0.6 (+0.012) | 2.4 (+0.049) |
| A | voynich+gibberish 3% s61 | C5 long | F,L | 545 | -0.1 (-0.005) | 2.1 (+0.052) | 0.9 (+0.020) |
| A | voynich+gibberish 3% s61 | C5 long | F,L,page | 344 | -0.2 (-0.009) | 2.0 (+0.061) | -0.1 (-0.002) |
| A | voynich+gibberish 3% s61 | C6 rare glyph | F,L | 159 | 2.5 (+0.079) | 1.8 (+0.074) | 1.4 (+0.049) |
| A | voynich+gibberish 3% s61 | C6 rare glyph | F,L,page | 128 | 2.2 (+0.078) | 0.4 (+0.020) | 2.1 (+0.072) |
| A | voynich+gibberish 3% s61 | C1 one glyph | F,L | 392 | -1.5 (-0.271) | -1.4 (-0.151) | -1.7 (-0.252) |
| A | voynich+gibberish 3% s61 | C1 one glyph | F,L,page | 96 | -2.0 (-0.148) | -0.7 (-0.081) | -0.7 (-0.094) |
| A | t331 s9 | C3 hapax | F,L | 1221 | 1.5 (+0.028) | 0.2 (+0.003) | -0.4 (-0.004) |
| A | t331 s9 | C3 hapax | F,L,page | 628 | -0.1 (-0.004) | -0.4 (-0.009) | -0.3 (-0.010) |
| A | t331 s9 | C5 long | F,L | 1113 | -2.6 (-0.043) | -0.6 (-0.012) | 0.7 (+0.009) |
| A | t331 s9 | C5 long | F,L,page | 776 | -1.5 (-0.035) | -0.4 (-0.010) | 1.2 (+0.024) |
| A | t331 s9 | C6 rare glyph | F,L | 126 | -0.7 (-0.019) | -0.4 (-0.024) | 0.4 (+0.024) |
| A | t331 s9 | C6 rare glyph | F,L,page | 76 | -0.8 (-0.039) | -0.1 (-0.016) | 2.5 (+0.140) |
| A | t331 s9 | C1 one glyph | F,L | 44 | 5.8 (+0.514) | 0.9 (+0.103) | -2.6 (-0.201) |
| A | t331 s9 | C1 one glyph | F,L,page | 30 | 3.6 (+0.545) | -0.2 (-0.072) | -1.7 (-0.278) |
| A | latin (fresh offset) | C3 hapax | F,L | 2171 | 0.5 (+0.004) | -0.2 (-0.002) | -0.1 (-0.001) |
| A | latin (fresh offset) | C3 hapax | F,L,page | 727 | 1.4 (+0.027) | -0.3 (-0.007) | -1.2 (-0.012) |
| A | latin (fresh offset) | C5 long | F,L | 445 | 0.3 (+0.004) | 1.2 (+0.017) | -0.7 (-0.009) |
| A | latin (fresh offset) | C5 long | F,L,page | 217 | 0.2 (+0.006) | 2.8 (+0.064) | -0.5 (-0.011) |
| A | latin (fresh offset) | C6 rare glyph | F,L | 109 | 1.4 (+0.054) | 1.6 (+0.045) | -2.2 (-0.065) |
| A | latin (fresh offset) | C6 rare glyph | F,L,page | 47 | -0.4 (-0.027) | 2.5 (+0.159) | -1.5 (-0.065) |
| A | latin (fresh offset) | C1 one glyph | F,L | 136 | -0.3 (-0.014) | 2.3 (+0.083) | -3.3 (-0.111) |
| A | latin (fresh offset) | C1 one glyph | F,L,page | 50 | 2.8 (+0.165) | 0.9 (+0.073) | -1.0 (-0.041) |
| B | voynich | C3 hapax | F,L | 1886 | 3.8 (+0.057) | 2.9 (+0.050) | 4.1 (+0.074) |
| B | voynich | C3 hapax | F,L,page | 1522 | 2.4 (+0.039) | 3.1 (+0.063) | 4.6 (+0.085) |
| B | voynich | C5 long | F,L | 2067 | 3.2 (+0.050) | 1.5 (+0.024) | -0.3 (-0.005) |
| B | voynich | C5 long | F,L,page | 1906 | 0.6 (+0.015) | 2.5 (+0.048) | 0.3 (+0.004) |
| B | voynich | C6 rare glyph | F,L | 923 | -0.8 (-0.012) | 3.1 (+0.080) | 3.2 (+0.050) |
| B | voynich | C6 rare glyph | F,L,page | 884 | -0.1 (-0.002) | 2.8 (+0.077) | 3.3 (+0.055) |
| B | voynich | C1 one glyph | F,L | 454 | -2.3 (-0.240) | -0.7 (-0.094) | -3.5 (-0.425) |
| B | voynich | C1 one glyph | F,L,page | 251 | -2.7 (-0.250) | -0.5 (-0.039) | -3.6 (-0.244) |
| B | voynich+gibberish 3% s61 | C3 hapax | F,L | 2364 | 6.8 (+0.091) | 5.9 (+0.099) | 7.4 (+0.117) |
| B | voynich+gibberish 3% s61 | C3 hapax | F,L,page | 1836 | 4.0 (+0.065) | 6.5 (+0.109) | 7.0 (+0.117) |
| B | voynich+gibberish 3% s61 | C5 long | F,L | 2221 | 3.2 (+0.044) | 2.0 (+0.029) | -0.1 (-0.003) |
| B | voynich+gibberish 3% s61 | C5 long | F,L,page | 2024 | 0.6 (+0.011) | 2.6 (+0.047) | 0.0 (+0.001) |
| B | voynich+gibberish 3% s61 | C6 rare glyph | F,L | 973 | -0.8 (-0.012) | 3.5 (+0.076) | 3.2 (+0.049) |
| B | voynich+gibberish 3% s61 | C6 rare glyph | F,L,page | 927 | -0.1 (-0.001) | 3.3 (+0.076) | 3.5 (+0.054) |
| B | voynich+gibberish 3% s61 | C1 one glyph | F,L | 457 | -2.2 (-0.219) | -0.8 (-0.081) | -3.4 (-0.415) |
| B | voynich+gibberish 3% s61 | C1 one glyph | F,L,page | 263 | -3.0 (-0.249) | -0.5 (-0.036) | -3.8 (-0.244) |
| B | t331 s9 | C3 hapax | F,L | 1715 | -0.7 (-0.012) | -1.2 (-0.019) | -0.9 (-0.014) |
| B | t331 s9 | C3 hapax | F,L,page | 1260 | -0.0 (-0.000) | 0.2 (+0.004) | -0.7 (-0.013) |
| B | t331 s9 | C5 long | F,L | 2764 | -2.6 (-0.037) | 0.1 (+0.001) | 0.6 (+0.007) |
| B | t331 s9 | C5 long | F,L,page | 2457 | -1.1 (-0.019) | 0.2 (+0.004) | -0.6 (-0.009) |
| B | t331 s9 | C6 rare glyph | F,L | 354 | -2.1 (-0.060) | -1.0 (-0.045) | -0.2 (-0.009) |
| B | t331 s9 | C6 rare glyph | F,L,page | 295 | -2.3 (-0.077) | -0.1 (-0.008) | 1.8 (+0.068) |
| B | t331 s9 | C1 one glyph | F,L | 103 | 7.8 (+0.507) | 2.4 (+0.292) | -0.7 (-0.031) |
| B | t331 s9 | C1 one glyph | F,L,page | 94 | 6.6 (+0.551) | 3.0 (+0.369) | 0.3 (+0.030) |
| B | latin (fresh offset) | C3 hapax | F,L | 3945 | 0.5 (+0.002) | -0.5 (-0.002) | 0.1 (+0.000) |
| B | latin (fresh offset) | C3 hapax | F,L,page | 2641 | 1.4 (+0.008) | 0.4 (+0.002) | 2.1 (+0.010) |
| B | latin (fresh offset) | C5 long | F,L | 1083 | 2.7 (+0.017) | 0.3 (+0.003) | -1.3 (-0.007) |
| B | latin (fresh offset) | C5 long | F,L,page | 855 | 0.6 (+0.005) | 0.5 (+0.006) | 0.7 (+0.004) |
| B | latin (fresh offset) | C6 rare glyph | F,L | 266 | 0.8 (+0.011) | -0.4 (-0.004) | -0.0 (-0.001) |
| B | latin (fresh offset) | C6 rare glyph | F,L,page | 199 | -0.8 (-0.017) | -0.6 (-0.017) | 0.4 (+0.008) |
| B | latin (fresh offset) | C1 one glyph | F,L | 417 | 1.9 (+0.039) | 1.1 (+0.021) | -0.8 (-0.017) |
| B | latin (fresh offset) | C1 one glyph | F,L,page | 287 | 0.7 (+0.020) | -0.2 (-0.004) | 0.7 (+0.011) |
