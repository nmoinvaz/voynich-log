## N1c: post-hoc null words with all three junction signs

Rules fixed in RULES.md (N1c) before running. Flag: Lambda_a = Lambda_L + Lambda_B + Lambda_R >= 10 nats with each side > 0, at least 10 mid-line tokens. kind: fresh = control not seen before the N1c rule; seen = text already scored under N1b (exploratory under N1c).

| Layout | Text | Kind | N1c planted flagged | N1c other flagged | N1b other flagged (same text) |
|---|---|---|---:|---:|---:|
| A | voynich | voynich | - | 0 | 0 |
| A | latin (fresh offset) | fresh | - | 1 | 2 |
| A | voynich+posthoc 3% s21 | fresh | 3/4 | 0 | 0 |
| A | voynich+posthoc 3% s22 | fresh | 2/4 | 0 | 0 |
| A | voynich+posthoc 3% s23 | fresh | 4/4 | 0 | 0 |
| A | voynich+posthoc 5% s21 | fresh | 4/4 | 0 | 0 |
| A | voynich+posthoc 5% s22 | fresh | 3/4 | 0 | 0 |
| A | voynich+posthoc 5% s23 | fresh | 3/4 | 0 | 0 |
| A | t331 s9 | fresh | - | 0 | 0 |
| A | latin (N1b offset) | seen | - | 1 | 2 |
| A | t331 s7 | seen | - | 0 | 1 |
| A | t331+onthefly s7 | seen | 0/4 | 0 | 0 |
| A | t331 s8 | seen | - | 0 | 1 |
| A | t331+onthefly s8 | seen | 0/4 | 0 | 1 |
| A | voynich+posthoc 1% s11 | seen | 3/4 | 0 | 0 |
| A | voynich+posthoc 1% s12 | seen | 1/4 | 0 | 0 |
| A | voynich+posthoc 1% s13 | seen | 1/4 | 0 | 0 |
| B | voynich | voynich | - | 0 | 0 |
| B | latin (fresh offset) | fresh | - | 2 | 4 |
| B | voynich+posthoc 3% s21 | fresh | 4/4 | 0 | 0 |
| B | voynich+posthoc 3% s22 | fresh | 4/4 | 0 | 0 |
| B | voynich+posthoc 3% s23 | fresh | 4/4 | 0 | 0 |
| B | voynich+posthoc 5% s21 | fresh | 4/4 | 0 | 0 |
| B | voynich+posthoc 5% s22 | fresh | 4/4 | 0 | 0 |
| B | voynich+posthoc 5% s23 | fresh | 4/4 | 0 | 0 |
| B | t331 s9 | fresh | - | 0 | 0 |
| B | latin (N1b offset) | seen | - | 1 | 3 |
| B | t331 s7 | seen | - | 0 | 0 |
| B | t331+onthefly s7 | seen | 0/4 | 0 | 1 |
| B | t331 s8 | seen | - | 0 | 0 |
| B | t331+onthefly s8 | seen | 0/4 | 0 | 1 |
| B | voynich+posthoc 1% s11 | seen | 3/4 | 0 | 0 |
| B | voynich+posthoc 1% s12 | seen | 4/4 | 0 | 0 |
| B | voynich+posthoc 1% s13 | seen | 4/4 | 0 | 0 |

### Flagged types (N1c or N1b) and planted types at 5%

| Layout | Text | Type | Planted | Mid-line tokens | Lambda_L | Lambda_B | Lambda_R | Lambda_a | N1c |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| A | latin (fresh offset) | uel | no | 34 | 3.3 | -1.3 | 11.1 | 13.2 | - |
| A | latin (fresh offset) | radix | no | 20 | 0.7 | 0.4 | 9.2 | 10.3 | flag |
| A | voynich+posthoc 3% s21 | ytar | yes | 85 | 6.7 | 14.3 | 10.9 | 31.9 | flag |
| A | voynich+posthoc 3% s21 | qokchod | yes | 82 | 4.6 | 6.0 | 12.5 | 23.1 | flag |
| A | voynich+posthoc 3% s21 | cheos | yes | 97 | 2.2 | 5.6 | 11.2 | 19.0 | flag |
| A | voynich+posthoc 3% s22 | cheos | yes | 113 | 3.4 | 2.7 | 19.2 | 25.3 | flag |
| A | voynich+posthoc 3% s22 | qokchod | yes | 89 | 11.8 | -2.2 | 8.8 | 18.3 | - |
| A | voynich+posthoc 3% s22 | daiiin | yes | 93 | 5.8 | 5.8 | 2.3 | 13.9 | flag |
| A | voynich+posthoc 3% s23 | qokchod | yes | 105 | 4.5 | 12.0 | 11.1 | 27.6 | flag |
| A | voynich+posthoc 3% s23 | ytar | yes | 78 | 5.5 | 7.0 | 14.0 | 26.6 | flag |
| A | voynich+posthoc 3% s23 | daiiin | yes | 104 | 3.4 | 12.2 | 9.3 | 25.0 | flag |
| A | voynich+posthoc 3% s23 | cheos | yes | 88 | 1.4 | 8.3 | 10.6 | 20.3 | flag |
| A | voynich+posthoc 5% s21 | daiiin | yes | 160 | 4.2 | 18.1 | 16.3 | 38.6 | flag |
| A | voynich+posthoc 5% s21 | ytar | yes | 152 | 0.8 | 19.8 | 10.7 | 31.4 | flag |
| A | voynich+posthoc 5% s21 | cheos | yes | 172 | 2.8 | 0.8 | 23.7 | 27.2 | flag |
| A | voynich+posthoc 5% s21 | qokchod | yes | 134 | 5.8 | 7.6 | 10.7 | 24.1 | flag |
| A | voynich+posthoc 5% s22 | ytar | yes | 157 | 12.8 | 7.0 | 17.1 | 36.9 | flag |
| A | voynich+posthoc 5% s22 | qokchod | yes | 154 | 11.1 | 14.9 | 9.1 | 35.1 | flag |
| A | voynich+posthoc 5% s22 | cheos | yes | 161 | 1.4 | 6.8 | 26.4 | 34.6 | flag |
| A | voynich+posthoc 5% s22 | daiiin | yes | 146 | 1.7 | 7.5 | 0.1 | 9.3 | - |
| A | voynich+posthoc 5% s23 | daiiin | yes | 162 | 5.1 | 19.7 | 16.3 | 41.1 | flag |
| A | voynich+posthoc 5% s23 | qokchod | yes | 163 | -2.4 | 19.1 | 16.6 | 33.3 | - |
| A | voynich+posthoc 5% s23 | cheos | yes | 157 | 5.1 | 10.5 | 17.6 | 33.2 | flag |
| A | voynich+posthoc 5% s23 | ytar | yes | 136 | 5.2 | 10.0 | 10.2 | 25.3 | flag |
| A | latin (N1b offset) | ad | no | 77 | 7.1 | 0.2 | 4.0 | 11.3 | flag |
| A | latin (N1b offset) | radix | no | 12 | 0.2 | -0.2 | 10.3 | 10.3 | - |
| A | t331 s7 | y | no | 52 | 17.3 | 0.6 | -4.7 | 13.2 | - |
| A | t331 s8 | y | no | 28 | 11.2 | 1.1 | -1.6 | 10.7 | - |
| A | t331+onthefly s8 | y | no | 42 | 12.0 | 5.8 | -7.0 | 10.8 | - |
| A | voynich+posthoc 1% s11 | qokchod | yes | 42 | 1.2 | 2.9 | 10.1 | 14.2 | flag |
| A | voynich+posthoc 1% s11 | daiiin | yes | 31 | 3.9 | 5.9 | 4.0 | 13.8 | flag |
| A | voynich+posthoc 1% s11 | ytar | yes | 32 | 3.8 | 4.9 | 2.0 | 10.6 | flag |
| A | voynich+posthoc 1% s12 | daiiin | yes | 37 | 10.7 | 4.4 | 2.7 | 17.8 | flag |
| A | voynich+posthoc 1% s12 | cheos | yes | 45 | 0.8 | -3.8 | 13.2 | 10.2 | - |
| A | voynich+posthoc 1% s13 | qokchod | yes | 33 | 2.3 | 4.2 | 3.9 | 10.4 | flag |
| B | latin (fresh offset) | uel | no | 57 | 4.3 | -0.4 | 14.6 | 18.5 | - |
| B | latin (fresh offset) | radix | no | 55 | 0.9 | 0.2 | 11.7 | 12.8 | flag |
| B | latin (fresh offset) | ad | no | 145 | 5.4 | 0.2 | 6.3 | 11.9 | flag |
| B | latin (fresh offset) | semen | no | 46 | 1.7 | -3.7 | 12.3 | 10.2 | - |
| B | voynich+posthoc 3% s21 | qotched | yes | 164 | 53.6 | 26.6 | 8.3 | 88.5 | flag |
| B | voynich+posthoc 3% s21 | dcheol | yes | 188 | 31.2 | 34.2 | 20.1 | 85.5 | flag |
| B | voynich+posthoc 3% s21 | qokeol | yes | 194 | 30.4 | 22.1 | 0.8 | 53.4 | flag |
| B | voynich+posthoc 3% s21 | chckhedy | yes | 195 | 13.8 | 17.0 | 20.8 | 51.6 | flag |
| B | voynich+posthoc 3% s22 | qotched | yes | 200 | 38.2 | 38.4 | 10.8 | 87.3 | flag |
| B | voynich+posthoc 3% s22 | dcheol | yes | 163 | 24.5 | 33.7 | 12.1 | 70.2 | flag |
| B | voynich+posthoc 3% s22 | qokeol | yes | 197 | 38.8 | 23.1 | 6.5 | 68.4 | flag |
| B | voynich+posthoc 3% s22 | chckhedy | yes | 181 | 0.3 | 21.6 | 29.2 | 51.1 | flag |
| B | voynich+posthoc 3% s23 | qokeol | yes | 195 | 36.8 | 30.7 | 12.4 | 79.9 | flag |
| B | voynich+posthoc 3% s23 | dcheol | yes | 176 | 14.8 | 29.3 | 18.1 | 62.3 | flag |
| B | voynich+posthoc 3% s23 | qotched | yes | 186 | 21.3 | 23.8 | 16.7 | 61.8 | flag |
| B | voynich+posthoc 3% s23 | chckhedy | yes | 184 | 6.4 | 23.4 | 22.9 | 52.7 | flag |
| B | voynich+posthoc 5% s21 | qotched | yes | 318 | 61.4 | 48.8 | 25.5 | 135.6 | flag |
| B | voynich+posthoc 5% s21 | qokeol | yes | 314 | 48.8 | 39.7 | 8.5 | 97.0 | flag |
| B | voynich+posthoc 5% s21 | chckhedy | yes | 306 | 8.8 | 46.4 | 41.7 | 96.9 | flag |
| B | voynich+posthoc 5% s21 | dcheol | yes | 302 | 23.2 | 29.0 | 19.7 | 71.9 | flag |
| B | voynich+posthoc 5% s22 | qokeol | yes | 332 | 56.6 | 37.0 | 10.7 | 104.3 | flag |
| B | voynich+posthoc 5% s22 | qotched | yes | 305 | 50.2 | 35.5 | 17.6 | 103.3 | flag |
| B | voynich+posthoc 5% s22 | chckhedy | yes | 309 | 14.5 | 44.1 | 33.6 | 92.1 | flag |
| B | voynich+posthoc 5% s22 | dcheol | yes | 294 | 23.2 | 52.4 | 15.8 | 91.4 | flag |
| B | voynich+posthoc 5% s23 | qotched | yes | 319 | 40.9 | 49.9 | 20.7 | 111.5 | flag |
| B | voynich+posthoc 5% s23 | chckhedy | yes | 309 | 16.5 | 39.6 | 46.6 | 102.7 | flag |
| B | voynich+posthoc 5% s23 | qokeol | yes | 322 | 33.8 | 33.9 | 22.8 | 90.5 | flag |
| B | voynich+posthoc 5% s23 | dcheol | yes | 290 | 10.9 | 50.9 | 16.6 | 78.3 | flag |
| B | latin (N1b offset) | radix | no | 95 | -10.0 | -2.3 | 27.4 | 15.2 | - |
| B | latin (N1b offset) | semen | no | 78 | -2.7 | -0.9 | 16.4 | 12.8 | - |
| B | latin (N1b offset) | quod | no | 50 | 0.1 | 1.8 | 10.7 | 12.6 | flag |
| B | t331+onthefly s7 | aram | yes | 238 | 86.6 | -25.3 | -29.2 | 32.1 | - |
| B | t331+onthefly s7 | y | no | 108 | 35.6 | 1.5 | -11.6 | 25.5 | - |
| B | t331+onthefly s8 | aram | yes | 260 | 85.0 | -30.6 | -10.0 | 44.4 | - |
| B | t331+onthefly s8 | y | no | 93 | 30.0 | 2.7 | -19.8 | 13.0 | - |
| B | voynich+posthoc 1% s11 | qotched | yes | 61 | 11.7 | 13.1 | 6.6 | 31.5 | flag |
| B | voynich+posthoc 1% s11 | chckhedy | yes | 60 | 1.5 | 8.3 | 8.4 | 18.2 | flag |
| B | voynich+posthoc 1% s11 | dcheol | yes | 63 | 5.8 | 6.0 | 3.4 | 15.2 | flag |
| B | voynich+posthoc 1% s11 | qokeol | yes | 78 | 11.2 | 3.3 | -2.9 | 11.6 | - |
| B | voynich+posthoc 1% s12 | dcheol | yes | 57 | 15.7 | 14.5 | 4.0 | 34.2 | flag |
| B | voynich+posthoc 1% s12 | qotched | yes | 50 | 13.0 | 9.6 | 3.1 | 25.7 | flag |
| B | voynich+posthoc 1% s12 | chckhedy | yes | 80 | 2.0 | 6.0 | 13.4 | 21.4 | flag |
| B | voynich+posthoc 1% s12 | qokeol | yes | 75 | 4.1 | 9.5 | 6.4 | 20.0 | flag |
| B | voynich+posthoc 1% s13 | qotched | yes | 73 | 23.6 | 7.9 | 13.3 | 44.8 | flag |
| B | voynich+posthoc 1% s13 | dcheol | yes | 58 | 2.1 | 15.9 | 5.0 | 23.0 | flag |
| B | voynich+posthoc 1% s13 | qokeol | yes | 68 | 5.5 | 7.8 | 7.3 | 20.5 | flag |
| B | voynich+posthoc 1% s13 | chckhedy | yes | 63 | 3.9 | 3.0 | 4.3 | 11.2 | flag |
