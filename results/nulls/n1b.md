## Null screen N1b / N2b and mixture share

Rules fixed in RULES.md (N1b / N2b) before running. Lambda in nats, summed over a type's mid-line tokens. N1b flag: Lambda_a >= 10 (post-hoc null beats content). N2b flag: Lambda_b >= 5 (left edge unlinked) and page dispersion D <= 1.5. Mixture: share of mid-line tokens assigned to null types at the maximum-likelihood type share, 95% profile interval.

| Layout | Text | Mid-line tokens | Planted share (mid-line) | Types >= 10 | N1b flagged (planted / other) | N2b flagged (planted / other) | Post-hoc mixture share [95%] | On-the-fly mixture share [95%] |
|---|---|---:|---:|---:|---|---|---|---|
| A | voynich | 8087 | 0.000 | 141 | - / 0 | - / 0 | 0.112 [0.093-0.130] | 0.241 [0.217-0.241] (edge) |
| A | latin | 8087 | 0.000 | 106 | - / 2 | - / 1 | 0.304 [0.300-0.304] (edge) | 0.317 [0.311-0.317] (edge) |
| A | voynich+posthoc 1% s11 | 8200 | 0.017 | 144 | 3/4 / 0 | 0/4 / 0 | 0.134 [0.116-0.152] | 0.255 [0.235-0.255] (edge) |
| A | voynich+posthoc 1% s12 | 8200 | 0.017 | 144 | 1/4 / 0 | 0/4 / 0 | 0.132 [0.113-0.150] | 0.244 [0.221-0.244] (edge) |
| A | voynich+posthoc 1% s13 | 8200 | 0.017 | 144 | 1/4 / 0 | 0/4 / 0 | 0.132 [0.114-0.151] | 0.256 [0.238-0.256] (edge) |
| A | voynich+posthoc 3% s11 | 8433 | 0.044 | 144 | 4/4 / 0 | 2/4 / 0 | 0.174 [0.156-0.193] | 0.278 [0.263-0.278] (edge) |
| A | voynich+posthoc 3% s12 | 8433 | 0.044 | 144 | 3/4 / 0 | 1/4 / 0 | 0.173 [0.155-0.191] | 0.262 [0.243-0.262] (edge) |
| A | voynich+posthoc 3% s13 | 8433 | 0.044 | 144 | 4/4 / 0 | 1/4 / 0 | 0.171 [0.152-0.191] | 0.271 [0.258-0.271] (edge) |
| A | voynich+posthoc 5% s11 | 8676 | 0.071 | 144 | 4/4 / 0 | 2/4 / 0 | 0.216 [0.196-0.235] | 0.316 [0.305-0.316] (edge) |
| A | voynich+posthoc 5% s12 | 8676 | 0.071 | 144 | 4/4 / 0 | 3/4 / 0 | 0.207 [0.188-0.225] | 0.291 [0.275-0.291] (edge) |
| A | voynich+posthoc 5% s13 | 8676 | 0.071 | 144 | 4/4 / 0 | 2/4 / 0 | 0.199 [0.179-0.219] | 0.302 [0.287-0.302] (edge) |
| A | voynich+posthoc40 3% s11 (40 types) | 8433 | 0.070 | 171 | 2/40 / 0 | 0/40 / 0 | 0.155 [0.136-0.174] | 0.245 [0.225-0.245] (edge) |
| A | t331 s7 | 7788 | 0.000 | 107 | - / 1 | - / 2 | 0.028 [0.015-0.041] | 0.108 [0.074-0.144] |
| A | t331+onthefly s7 | 8080 | 0.056 | 109 | 0/4 / 0 | 2/4 / 1 | 0.020 [0.008-0.034] | 0.165 [0.132-0.199] |
| A | t331 s8 | 7780 | 0.000 | 102 | - / 1 | - / 0 | 0.027 [0.017-0.038] | 0.085 [0.056-0.116] |
| A | t331+onthefly s8 | 8072 | 0.054 | 105 | 0/4 / 1 | 1/4 / 1 | 0.053 [0.039-0.067] | 0.152 [0.121-0.185] |
| B | voynich | 18078 | 0.000 | 263 | - / 0 | - / 0 | 0.023 [0.016-0.029] | 0.085 [0.069-0.100] |
| B | latin | 18078 | 0.000 | 246 | - / 3 | - / 4 | 0.272 [0.266-0.272] (edge) | 0.333 [0.330-0.333] (edge) |
| B | voynich+posthoc 1% s11 | 18310 | 0.014 | 265 | 4/4 / 0 | 2/4 / 0 | 0.040 [0.034-0.046] | 0.098 [0.083-0.114] |
| B | voynich+posthoc 1% s12 | 18310 | 0.014 | 265 | 4/4 / 0 | 2/4 / 0 | 0.040 [0.034-0.046] | 0.096 [0.080-0.111] |
| B | voynich+posthoc 1% s13 | 18310 | 0.014 | 265 | 4/4 / 0 | 2/4 / 0 | 0.039 [0.033-0.045] | 0.098 [0.082-0.114] |
| B | voynich+posthoc 3% s11 | 18789 | 0.039 | 265 | 4/4 / 0 | 4/4 / 0 | 0.062 [0.056-0.069] | 0.126 [0.110-0.141] |
| B | voynich+posthoc 3% s12 | 18789 | 0.039 | 265 | 4/4 / 0 | 4/4 / 0 | 0.067 [0.061-0.073] | 0.112 [0.097-0.128] |
| B | voynich+posthoc 3% s13 | 18789 | 0.039 | 265 | 4/4 / 0 | 4/4 / 1 | 0.062 [0.056-0.068] | 0.118 [0.103-0.134] |
| B | voynich+posthoc 5% s11 | 19288 | 0.064 | 265 | 4/4 / 0 | 4/4 / 1 | 0.087 [0.081-0.094] | 0.140 [0.124-0.156] |
| B | voynich+posthoc 5% s12 | 19288 | 0.064 | 265 | 4/4 / 0 | 4/4 / 1 | 0.091 [0.085-0.097] | 0.137 [0.122-0.152] |
| B | voynich+posthoc 5% s13 | 19288 | 0.064 | 265 | 4/4 / 0 | 4/4 / 0 | 0.087 [0.081-0.093] | 0.141 [0.126-0.156] |
| B | voynich+posthoc40 3% s11 (40 types) | 18789 | 0.050 | 299 | 6/40 / 0 | 0/40 / 0 | 0.069 [0.063-0.076] | 0.115 [0.099-0.132] |
| B | t331 s7 | 17870 | 0.000 | 220 | - / 0 | - / 3 | 0.008 [0.003-0.012] | 0.063 [0.051-0.076] |
| B | t331+onthefly s7 | 18588 | 0.052 | 216 | 1/4 / 1 | 4/4 / 3 | 0.031 [0.027-0.035] | 0.118 [0.107-0.130] |
| B | t331 s8 | 17862 | 0.000 | 215 | - / 0 | - / 5 | 0.003 [0.000-0.007] | 0.074 [0.060-0.087] |
| B | t331+onthefly s8 | 18656 | 0.054 | 212 | 1/4 / 1 | 4/4 / 2 | 0.026 [0.023-0.030] | 0.107 [0.097-0.118] |

### Types flagged in unplanted texts, and the top candidates in the Voynich

| Layout | Text | Type | Mid-line tokens | Lambda_a | Lambda_b | D | rho_L | rho_R | rho_B | Flags |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | voynich | shy | 52 | -12.7 | 5.2 | 1.58 | -0.19 | 1.22 | -0.37 | - |
| A | voynich | ckhol | 18 | 2.9 | 3.9 | 1.42 | -0.07 | -0.25 | -0.16 | - |
| A | voynich | okeol | 34 | 3.8 | 3.6 | 2.04 | -0.82 | -0.30 | 0.04 | - |
| A | voynich | ykeey | 16 | 2.0 | 3.1 | 0.99 | -0.75 | 0.64 | 0.37 | - |
| A | voynich | d | 27 | -8.0 | 3.1 | 1.95 | -0.21 | 0.70 | -0.40 | - |
| A | voynich | qodaiin | 14 | 3.0 | 1.3 | 1.26 | 0.08 | 0.33 | 0.89 | - |
| A | voynich | sho | 74 | -4.8 | 2.8 | 1.70 | 0.24 | 0.28 | -0.29 | - |
| A | voynich | cthody | 12 | 2.1 | 2.6 | 1.22 | -0.85 | -0.03 | -0.01 | - |
| A | latin | ad | 77 | 11.8 | 7.1 | 1.30 | -0.25 | 0.34 | 0.53 | f1 f2 |
| A | latin | radix | 12 | 10.3 | 0.2 | 1.36 | 0.32 | -0.23 | 0.33 | f1 |
| A | t331 s7 | y | 52 | 13.6 | 17.3 | 1.04 | -1.65 | 1.03 | 0.58 | f1 f2 |
| A | t331 s7 | ol | 57 | -6.8 | 6.2 | 0.98 | -0.83 | 1.14 | -0.08 | f2 |
| A | t331 s8 | y | 28 | 10.5 | 11.2 | 1.15 | -1.17 | 0.84 | 0.78 | f1 |
| B | voynich | shor | 19 | 9.5 | -2.5 | 1.34 | 1.09 | -0.27 | 0.93 | - |
| B | voynich | okedy | 101 | -19.5 | 4.7 | 3.67 | -0.18 | 0.86 | 0.12 | - |
| B | voynich | saiin | 33 | -14.0 | 4.4 | 1.37 | 0.13 | 1.22 | -0.37 | - |
| B | voynich | shedain | 11 | 4.3 | 0.0 | 1.26 | 0.50 | -1.13 | -0.39 | - |
| B | voynich | ypchedy | 10 | 4.2 | 2.1 | 2.46 | -0.80 | -0.72 | 0.32 | - |
| B | voynich | chody | 42 | -14.9 | 4.2 | 1.43 | -0.14 | 0.82 | -0.38 | - |
| B | voynich | cheos | 18 | -0.1 | 3.2 | 1.41 | -0.64 | 0.27 | -0.15 | - |
| B | voynich | chedain | 16 | 3.2 | 1.1 | 1.30 | 0.05 | 0.58 | 0.84 | - |
| B | latin | ut | 95 | 0.3 | 5.4 | 1.06 | -0.22 | 1.93 | 0.10 | f2 |
| B | latin | ad | 148 | 0.1 | 11.1 | 1.25 | -0.36 | 0.78 | -0.02 | f2 |
| B | latin | quod | 50 | 12.6 | 0.1 | 0.75 | 0.51 | -0.70 | 1.22 | f1 |
| B | latin | aut | 116 | 3.2 | 9.3 | 1.35 | -0.44 | 1.12 | -0.16 | f2 |
| B | latin | radix | 95 | 15.5 | -10.0 | 1.99 | 1.01 | -0.07 | -0.01 | f1 |
| B | latin | semen | 78 | 12.9 | -2.7 | 1.12 | 1.44 | -0.45 | 0.30 | f1 |
| B | latin | folia | 81 | -2.0 | 5.1 | 1.42 | -0.26 | 2.42 | -0.30 | f2 |
| B | t331 s7 | aiin | 75 | 0.8 | 21.7 | 1.24 | 0.34 | 0.84 | 0.22 | f2 |
| B | t331 s7 | y | 94 | 3.2 | 21.1 | 0.92 | -0.53 | 1.31 | 0.65 | f2 |
| B | t331 s7 | daiin | 319 | -122.7 | 6.4 | 1.27 | 0.46 | 1.08 | 0.19 | f2 |
| B | t331 s8 | y | 109 | -6.9 | 22.5 | 1.02 | -0.33 | 1.08 | 0.25 | f2 |
| B | t331 s8 | aiin | 63 | -3.3 | 14.2 | 1.19 | 0.37 | 0.62 | -0.07 | f2 |
| B | t331 s8 | dain | 150 | -40.0 | 6.9 | 1.03 | 0.22 | 0.96 | 0.25 | f2 |
| B | t331 s8 | dy | 153 | -36.7 | 5.2 | 0.94 | 0.30 | 0.76 | 0.07 | f2 |
| B | t331 s8 | okedy | 39 | -11.1 | 5.3 | 1.12 | -0.53 | 1.46 | 0.18 | f2 |

### Planted types

| Layout | Text | Type | Mid-line tokens | Lambda_a | Lambda_b | D | N1b | N2b |
|---|---|---|---:|---:|---:|---:|---|---|
| A | voynich+posthoc 1% s11 | qokchod | 42 | 14.8 | 1.2 | 1.09 | flag | - |
| A | voynich+posthoc 1% s11 | ytar | 32 | 10.7 | 3.8 | 0.99 | flag | - |
| A | voynich+posthoc 1% s11 | cheos | 37 | 2.4 | -1.0 | 0.80 | - | - |
| A | voynich+posthoc 1% s11 | daiiin | 31 | 13.9 | 3.9 | 0.97 | flag | - |
| A | voynich+posthoc 1% s12 | ytar | 31 | 3.4 | 1.8 | 0.95 | - | - |
| A | voynich+posthoc 1% s12 | daiiin | 37 | 18.4 | 10.7 | 0.89 | flag | - |
| A | voynich+posthoc 1% s12 | cheos | 45 | 9.9 | 0.8 | 0.99 | - | - |
| A | voynich+posthoc 1% s12 | qokchod | 29 | 7.1 | 1.7 | 0.92 | - | - |
| A | voynich+posthoc 1% s13 | cheos | 48 | 2.4 | -2.6 | 0.88 | - | - |
| A | voynich+posthoc 1% s13 | qokchod | 33 | 11.1 | 2.3 | 0.98 | flag | - |
| A | voynich+posthoc 1% s13 | daiiin | 34 | 7.6 | -1.3 | 1.06 | - | - |
| A | voynich+posthoc 1% s13 | ytar | 27 | 7.3 | 2.0 | 0.97 | - | - |
| A | voynich+posthoc 3% s11 | qokchod | 91 | 26.1 | 5.5 | 1.07 | flag | flag |
| A | voynich+posthoc 3% s11 | cheos | 96 | 30.2 | 3.8 | 0.96 | flag | - |
| A | voynich+posthoc 3% s11 | ytar | 91 | 21.3 | 4.0 | 0.98 | flag | - |
| A | voynich+posthoc 3% s11 | daiiin | 97 | 29.1 | 10.9 | 0.96 | flag | flag |
| A | voynich+posthoc 3% s12 | qokchod | 82 | 13.8 | 7.8 | 1.10 | flag | flag |
| A | voynich+posthoc 3% s12 | cheos | 108 | 33.6 | 3.0 | 1.23 | flag | - |
| A | voynich+posthoc 3% s12 | daiiin | 99 | 16.8 | 2.6 | 1.05 | flag | - |
| A | voynich+posthoc 3% s12 | ytar | 86 | 7.3 | 1.7 | 1.03 | - | - |
| A | voynich+posthoc 3% s13 | qokchod | 104 | 15.8 | -2.8 | 0.93 | flag | - |
| A | voynich+posthoc 3% s13 | daiiin | 90 | 18.1 | 3.0 | 0.89 | flag | - |
| A | voynich+posthoc 3% s13 | ytar | 110 | 25.9 | 5.1 | 0.80 | flag | flag |
| A | voynich+posthoc 3% s13 | cheos | 71 | 12.1 | -0.1 | 1.03 | flag | - |
| A | voynich+posthoc 5% s11 | cheos | 163 | 40.5 | 3.1 | 1.11 | flag | - |
| A | voynich+posthoc 5% s11 | daiiin | 150 | 27.5 | 2.8 | 1.07 | flag | - |
| A | voynich+posthoc 5% s11 | qokchod | 146 | 29.9 | 6.4 | 0.92 | flag | flag |
| A | voynich+posthoc 5% s11 | ytar | 159 | 49.1 | 12.6 | 0.99 | flag | flag |
| A | voynich+posthoc 5% s12 | cheos | 152 | 39.6 | 5.1 | 1.01 | flag | flag |
| A | voynich+posthoc 5% s12 | daiiin | 157 | 34.7 | 8.1 | 1.24 | flag | flag |
| A | voynich+posthoc 5% s12 | qokchod | 152 | 42.8 | 10.3 | 0.91 | flag | flag |
| A | voynich+posthoc 5% s12 | ytar | 157 | 29.1 | 3.2 | 1.09 | flag | - |
| A | voynich+posthoc 5% s13 | cheos | 156 | 25.9 | 5.8 | 0.96 | flag | flag |
| A | voynich+posthoc 5% s13 | daiiin | 141 | 22.2 | 3.2 | 0.74 | flag | - |
| A | voynich+posthoc 5% s13 | ytar | 157 | 29.0 | 4.8 | 0.82 | flag | - |
| A | voynich+posthoc 5% s13 | qokchod | 164 | 27.7 | 7.7 | 0.99 | flag | flag |
| A | t331+onthefly s7 | chety | 95 | -15.3 | 3.0 | 0.89 | - | - |
| A | t331+onthefly s7 | dary | 113 | -17.6 | 2.9 | 0.96 | - | - |
| A | t331+onthefly s7 | sheaiin | 118 | -11.5 | 5.7 | 0.98 | - | flag |
| A | t331+onthefly s7 | tchey | 125 | -13.2 | 14.3 | 0.95 | - | flag |
| A | t331+onthefly s8 | qoteol | 107 | 7.5 | 15.0 | 1.12 | - | flag |
| A | t331+onthefly s8 | daly | 109 | -19.2 | 5.0 | 1.00 | - | - |
| A | t331+onthefly s8 | sheody | 117 | -16.6 | 4.5 | 0.86 | - | - |
| A | t331+onthefly s8 | chety | 104 | -19.1 | 5.0 | 0.80 | - | - |
| B | voynich+posthoc 1% s11 | chckhedy | 60 | 18.8 | 1.5 | 1.23 | flag | - |
| B | voynich+posthoc 1% s11 | qotched | 61 | 31.6 | 11.7 | 1.57 | flag | - |
| B | voynich+posthoc 1% s11 | dcheol | 63 | 16.0 | 5.8 | 1.22 | flag | flag |
| B | voynich+posthoc 1% s11 | qokeol | 78 | 12.8 | 11.2 | 0.96 | flag | flag |
| B | voynich+posthoc 1% s12 | qokeol | 75 | 19.3 | 4.1 | 0.99 | flag | - |
| B | voynich+posthoc 1% s12 | dcheol | 57 | 34.9 | 15.7 | 1.00 | flag | flag |
| B | voynich+posthoc 1% s12 | chckhedy | 80 | 21.9 | 2.0 | 0.84 | flag | - |
| B | voynich+posthoc 1% s12 | qotched | 50 | 26.0 | 13.0 | 1.13 | flag | flag |
| B | voynich+posthoc 1% s13 | dcheol | 58 | 22.8 | 2.1 | 0.75 | flag | - |
| B | voynich+posthoc 1% s13 | qotched | 73 | 44.4 | 23.6 | 1.31 | flag | flag |
| B | voynich+posthoc 1% s13 | chckhedy | 63 | 11.5 | 3.9 | 1.02 | flag | - |
| B | voynich+posthoc 1% s13 | qokeol | 68 | 19.9 | 5.5 | 0.75 | flag | flag |
| B | voynich+posthoc 3% s11 | chckhedy | 186 | 65.6 | 9.4 | 0.95 | flag | flag |
| B | voynich+posthoc 3% s11 | qotched | 171 | 58.0 | 29.9 | 1.06 | flag | flag |
| B | voynich+posthoc 3% s11 | dcheol | 188 | 53.4 | 9.6 | 0.81 | flag | flag |
| B | voynich+posthoc 3% s11 | qokeol | 196 | 65.4 | 31.3 | 1.19 | flag | flag |
| B | voynich+posthoc 3% s12 | dcheol | 179 | 60.9 | 23.5 | 1.13 | flag | flag |
| B | voynich+posthoc 3% s12 | chckhedy | 179 | 46.0 | 13.4 | 0.96 | flag | flag |
| B | voynich+posthoc 3% s12 | qotched | 186 | 97.2 | 49.0 | 1.01 | flag | flag |
| B | voynich+posthoc 3% s12 | qokeol | 197 | 56.2 | 25.9 | 1.10 | flag | flag |
| B | voynich+posthoc 3% s13 | qokeol | 196 | 59.1 | 28.0 | 0.90 | flag | flag |
| B | voynich+posthoc 3% s13 | qotched | 189 | 74.9 | 29.0 | 0.97 | flag | flag |
| B | voynich+posthoc 3% s13 | chckhedy | 191 | 59.6 | 9.0 | 0.77 | flag | flag |
| B | voynich+posthoc 3% s13 | dcheol | 165 | 72.3 | 19.6 | 0.98 | flag | flag |
| B | voynich+posthoc 5% s11 | chckhedy | 331 | 92.0 | 10.9 | 0.94 | flag | flag |
| B | voynich+posthoc 5% s11 | dcheol | 293 | 88.3 | 15.2 | 0.83 | flag | flag |
| B | voynich+posthoc 5% s11 | qotched | 300 | 109.9 | 44.2 | 0.66 | flag | flag |
| B | voynich+posthoc 5% s11 | qokeol | 316 | 122.3 | 41.9 | 1.14 | flag | flag |
| B | voynich+posthoc 5% s12 | dcheol | 309 | 74.7 | 18.4 | 0.91 | flag | flag |
| B | voynich+posthoc 5% s12 | qotched | 310 | 117.8 | 54.0 | 0.94 | flag | flag |
| B | voynich+posthoc 5% s12 | qokeol | 274 | 89.4 | 45.2 | 1.18 | flag | flag |
| B | voynich+posthoc 5% s12 | chckhedy | 347 | 116.5 | 17.2 | 0.98 | flag | flag |
| B | voynich+posthoc 5% s13 | chckhedy | 316 | 102.3 | 11.1 | 0.72 | flag | flag |
| B | voynich+posthoc 5% s13 | qotched | 288 | 131.6 | 63.1 | 0.77 | flag | flag |
| B | voynich+posthoc 5% s13 | qokeol | 308 | 107.2 | 37.6 | 0.93 | flag | flag |
| B | voynich+posthoc 5% s13 | dcheol | 328 | 74.8 | 19.3 | 0.90 | flag | flag |
| B | t331+onthefly s7 | aram | 238 | 32.0 | 86.6 | 0.86 | flag | flag |
| B | t331+onthefly s7 | chocthy | 215 | -60.7 | 18.8 | 1.06 | - | flag |
| B | t331+onthefly s7 | shdar | 261 | -37.8 | 37.9 | 0.99 | - | flag |
| B | t331+onthefly s7 | olsheey | 248 | -95.1 | 13.4 | 1.22 | - | flag |
| B | t331+onthefly s8 | shaiin | 253 | -40.3 | 39.8 | 0.78 | - | flag |
| B | t331+onthefly s8 | chockhy | 227 | -42.4 | 23.2 | 0.90 | - | flag |
| B | t331+onthefly s8 | oral | 270 | -72.1 | 20.2 | 1.20 | - | flag |
| B | t331+onthefly s8 | aram | 260 | 43.8 | 85.0 | 0.71 | flag | flag |
