## N3: null glyph glued on a word (prefix and suffix)

Rules fixed in RULES.md before running. psi: 0 = the neighbor across the space was fitted to the word with g, 1 = fitted to the word without g (g transparent, as a post-hoc null). Testable: se <= 0.2. Flag: psi >= 0.5. Positive control (Voynich only): g glued onto the same number of random in-line words.

| Layout | Text | Side | Glyph g | Tokens | psi | se | Flag | Planted psi | Planted se | Control |
|---|---|---|---|---:|---:|---:|---|---:|---:|---|
| A | voynich | prefix | ch | 1330 | 0.13 | 0.05 | test | 0.80 | 0.05 | pass |
| A | voynich | prefix | d | 1224 | -0.01 | 0.02 | test | 0.78 | 0.05 | pass |
| A | voynich | prefix | o | 1014 | 0.06 | 0.02 | test | 0.88 | 0.06 | pass |
| A | voynich | prefix | q | 618 | -0.02 | 0.06 | test | 0.91 | 0.07 | pass |
| A | voynich | prefix | sh | 553 | 0.32 | 0.08 | test | 0.88 | 0.08 | pass |
| A | voynich | prefix | cth | 302 | -0.01 | 0.09 | test | 0.96 | 0.10 | pass |
| A | voynich | prefix | k | 286 | 0.01 | 0.04 | test | 1.05 | 0.08 | pass |
| A | voynich | prefix | y | 267 | 0.09 | 0.06 | test | 0.80 | 0.12 | pass |
| A | voynich | prefix | s | 166 | -0.09 | 0.08 | test | 0.75 | 0.15 | pass |
| A | voynich | prefix | t | 163 | 0.04 | 0.05 | test | 0.99 | 0.12 | pass |
| A | voynich | prefix | a | 115 | 0.05 | 0.05 | test | 0.95 | 0.11 | pass |
| A | voynich | suffix | l | 1257 | 0.02 | 0.02 | test | 0.88 | 0.05 | pass |
| A | voynich | suffix | r | 940 | 0.03 | 0.02 | test | 0.96 | 0.06 | pass |
| A | voynich | suffix | y | 870 | 0.10 | 0.02 | test | 0.82 | 0.06 | pass |
| A | voynich | suffix | o | 247 | 0.13 | 0.06 | test | 0.89 | 0.10 | pass |
| A | voynich | suffix | s | 146 | 0.04 | 0.05 | test | 1.14 | 0.12 | pass |
| A | latin (fresh offset) | prefix | e | 614 | -0.01 | 0.06 | test | - | - | - |
| A | latin (fresh offset) | prefix | i | 307 | 0.50 | 0.18 | flag | - | - | - |
| A | latin (fresh offset) | prefix | a | 145 | -0.64 | 0.27 | - | - | - | - |
| A | latin (fresh offset) | suffix | t | 551 | -0.11 | 0.13 | test | - | - | - |
| A | latin (fresh offset) | suffix | s | 285 | 0.20 | 0.18 | test | - | - | - |
| A | latin (fresh offset) | suffix | n | 283 | -0.16 | 0.09 | test | - | - | - |
| A | latin (fresh offset) | suffix | e | 174 | 0.23 | 0.24 | - | - | - | - |
| A | latin (fresh offset) | suffix | d | 160 | 0.54 | 0.19 | flag | - | - | - |
| A | latin (fresh offset) | suffix | m | 150 | 0.51 | 0.25 | - | - | - | - |
| A | t331 s9 | prefix | q | 1146 | 0.05 | 0.03 | test | - | - | - |
| A | t331 s9 | prefix | d | 943 | -0.01 | 0.02 | test | - | - | - |
| A | t331 s9 | prefix | o | 812 | 0.02 | 0.03 | test | - | - | - |
| A | t331 s9 | prefix | ch | 255 | -0.08 | 0.08 | test | - | - | - |
| A | t331 s9 | prefix | sh | 201 | 0.29 | 0.12 | test | - | - | - |
| A | t331 s9 | prefix | y | 200 | -0.05 | 0.07 | test | - | - | - |
| A | t331 s9 | prefix | l | 176 | -0.18 | 0.11 | test | - | - | - |
| A | t331 s9 | prefix | k | 130 | -0.00 | 0.05 | test | - | - | - |
| A | t331 s9 | prefix | s | 128 | 0.11 | 0.07 | test | - | - | - |
| A | t331 s9 | suffix | y | 514 | -0.02 | 0.05 | test | - | - | - |
| A | t331 s9 | suffix | l | 197 | 0.07 | 0.05 | test | - | - | - |
| A | t331 s9 | suffix | r | 171 | -0.04 | 0.04 | test | - | - | - |
| B | voynich | prefix | o | 3942 | -0.02 | 0.02 | test | 0.92 | 0.02 | pass |
| B | voynich | prefix | q | 3387 | -0.01 | 0.02 | test | 0.95 | 0.02 | pass |
| B | voynich | prefix | ch | 1240 | 0.01 | 0.03 | test | 0.95 | 0.04 | pass |
| B | voynich | prefix | d | 1026 | 0.01 | 0.02 | test | 0.99 | 0.05 | pass |
| B | voynich | prefix | l | 1005 | 0.04 | 0.03 | test | 0.96 | 0.04 | pass |
| B | voynich | prefix | a | 725 | 0.05 | 0.02 | test | 1.01 | 0.04 | pass |
| B | voynich | prefix | sh | 557 | 0.09 | 0.04 | test | 0.99 | 0.06 | pass |
| B | voynich | prefix | k | 427 | 0.01 | 0.02 | test | 0.94 | 0.06 | pass |
| B | voynich | prefix | y | 408 | 0.12 | 0.05 | test | 0.98 | 0.07 | pass |
| B | voynich | prefix | r | 269 | -0.03 | 0.03 | test | 1.02 | 0.08 | pass |
| B | voynich | prefix | s | 218 | -0.00 | 0.04 | test | 1.04 | 0.10 | pass |
| B | voynich | prefix | t | 210 | 0.01 | 0.04 | test | 0.92 | 0.09 | pass |
| B | voynich | suffix | y | 3818 | 0.06 | 0.02 | test | 0.99 | 0.02 | pass |
| B | voynich | suffix | l | 1724 | 0.00 | 0.02 | test | 1.04 | 0.04 | pass |
| B | voynich | suffix | r | 1152 | -0.03 | 0.01 | test | 1.03 | 0.04 | pass |
| B | voynich | suffix | s | 162 | 0.09 | 0.04 | test | 1.00 | 0.09 | pass |
| B | voynich | suffix | o | 130 | 0.02 | 0.08 | test | 1.01 | 0.10 | pass |
| B | latin (fresh offset) | prefix | e | 1331 | 0.07 | 0.05 | test | - | - | - |
| B | latin (fresh offset) | prefix | i | 801 | -0.04 | 0.12 | test | - | - | - |
| B | latin (fresh offset) | prefix | a | 461 | -0.10 | 0.17 | test | - | - | - |
| B | latin (fresh offset) | prefix | c | 291 | -0.17 | 0.16 | test | - | - | - |
| B | latin (fresh offset) | prefix | u | 189 | 0.47 | 0.20 | test | - | - | - |
| B | latin (fresh offset) | prefix | n | 157 | -0.08 | 0.15 | test | - | - | - |
| B | latin (fresh offset) | prefix | s | 149 | 0.44 | 0.22 | - | - | - | - |
| B | latin (fresh offset) | suffix | t | 1244 | 0.25 | 0.11 | test | - | - | - |
| B | latin (fresh offset) | suffix | s | 729 | -0.01 | 0.13 | test | - | - | - |
| B | latin (fresh offset) | suffix | n | 721 | 0.17 | 0.08 | test | - | - | - |
| B | latin (fresh offset) | suffix | m | 557 | 0.17 | 0.19 | test | - | - | - |
| B | latin (fresh offset) | suffix | e | 488 | 0.46 | 0.17 | test | - | - | - |
| B | latin (fresh offset) | suffix | i | 324 | 0.43 | 0.18 | test | - | - | - |
| B | latin (fresh offset) | suffix | d | 322 | 0.73 | 0.13 | flag | - | - | - |
| B | latin (fresh offset) | suffix | a | 305 | 0.16 | 0.18 | test | - | - | - |
| B | latin (fresh offset) | suffix | x | 174 | -0.32 | 0.11 | test | - | - | - |
| B | latin (fresh offset) | suffix | c | 165 | 0.37 | 0.19 | test | - | - | - |
| B | latin (fresh offset) | suffix | o | 149 | 0.70 | 0.19 | flag | - | - | - |
| B | t331 s9 | prefix | o | 2855 | 0.00 | 0.02 | test | - | - | - |
| B | t331 s9 | prefix | q | 2291 | 0.01 | 0.01 | test | - | - | - |
| B | t331 s9 | prefix | d | 1938 | -0.00 | 0.02 | test | - | - | - |
| B | t331 s9 | prefix | l | 635 | -0.09 | 0.03 | test | - | - | - |
| B | t331 s9 | prefix | y | 615 | 0.07 | 0.04 | test | - | - | - |
| B | t331 s9 | prefix | ch | 577 | 0.07 | 0.05 | test | - | - | - |
| B | t331 s9 | prefix | sh | 466 | 0.03 | 0.07 | test | - | - | - |
| B | t331 s9 | prefix | s | 323 | 0.06 | 0.04 | test | - | - | - |
| B | t331 s9 | prefix | k | 273 | -0.01 | 0.03 | test | - | - | - |
| B | t331 s9 | prefix | t | 150 | 0.03 | 0.06 | test | - | - | - |
| B | t331 s9 | prefix | p | 127 | 0.07 | 0.06 | test | - | - | - |
| B | t331 s9 | prefix | r | 127 | 0.04 | 0.04 | test | - | - | - |
| B | t331 s9 | suffix | y | 2566 | -0.02 | 0.02 | test | - | - | - |
| B | t331 s9 | suffix | l | 568 | -0.05 | 0.04 | test | - | - | - |
| B | t331 s9 | suffix | r | 479 | 0.00 | 0.02 | test | - | - | - |
| B | t331 s9 | suffix | d | 260 | 0.05 | 0.04 | test | - | - | - |
| B | t331 s9 | suffix | s | 189 | 0.01 | 0.04 | test | - | - | - |
