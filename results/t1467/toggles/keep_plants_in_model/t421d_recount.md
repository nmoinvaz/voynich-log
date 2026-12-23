## T421d: are the rare glyphs slips of a common glyph, judged by their neighbors?

Features: unit before, unit after, word's place in the line; naive Bayes per common unit (20 commonest with >= 200 tokens). LL = mean log-likelihood of the glyph's tokens; 200 draws per control at the glyph's own count; support from 1000 page bootstraps.

### Controls

| Transcription | Glyph | n | Slip source named | Slip LL mean (5th pct) | Letter best-other LL mean (95th pct) | Pass |
|---|---|---:|---:|---:|---:|---|
| ZL | `g` | 114 | 1.00 | -3.37 (-4.71) | -4.99 (-2.86) | FAIL |
| ZL | `x` | 19 | 0.95 | -3.17 (-4.72) | -4.82 (-2.84) | FAIL |
| ZL | `b` | 15 | 0.95 | -3.22 (-4.97) | -4.82 (-2.59) | FAIL |
| ZL | `j` | 10 | 0.91 | -3.52 (-4.98) | -4.81 (-2.41) | FAIL |
| ZL | `c` | 94 | 1.00 | -3.29 (-4.48) | -4.76 (-2.57) | FAIL |
| ZL | `h` | 183 | 1.00 | -3.17 (-4.30) | -4.95 (-2.91) | FAIL |
| IT | `g` | 70 | 0.99 | -3.28 (-4.75) | -4.89 (-2.86) | FAIL |
| IT | `x` | 25 | 0.99 | -3.43 (-4.80) | -4.97 (-2.86) | FAIL |
| IT | `c` | 115 | 1.00 | -3.34 (-4.42) | -4.83 (-2.51) | FAIL |
| IT | `h` | 162 | 1.00 | -3.29 (-4.36) | -4.90 (-2.98) | FAIL |

### Voynich

| Transcription | Glyph | Tokens | Best units (LL) | Support | Slip-of-c* bar (5th pct) | Letter 95th pct | Before (top 3) | After (top 3) | Reading |
|---|---|---|---|---:|---:|---:|---|---|---|
| ZL | `g` | 114 (A 67, B 47) | `m` -5.42, `s` -5.70, `y` -6.34 | 0.85 | -1.87 | -2.86 | `e` 0.17, `a` 0.16, `o` 0.14 | `$` 0.95, `o` 0.03, `a` 0.02 | not scored |
| ZL | `x` | 19 (A 0, B 19) | `s` -5.24, `f` -5.95, `d` -6.25 | 0.99 | -4.63 | -2.84 | `^` 0.32, `l` 0.16, `r` 0.16 | `o` 0.37, `$` 0.26, `a` 0.26 | not scored |
| ZL | `b` | 15 (A 13, B 2) | `y` -2.48, `s` -3.51, `d` -4.79 | 1.00 | -4.35 | -2.59 | `e` 1.00 | `$` 1.00 | not scored |
| ZL | `j` | 10 (A 6, B 4) | `r` -4.41, `l` -4.90, `s` -5.65 | 0.93 | -3.92 | -2.41 | `a` 0.40, `o` 0.40, `^` 0.10 | `y` 0.40, `$` 0.30, `a` 0.30 | not scored |
| ZL | `c` | 94 (A 68, B 26) | `o` -6.05, `l` -7.68, `y` -8.08 | 1.00 | -5.19 | -2.57 | `^` 0.46, `o` 0.18, `ch` 0.10 | `t` 0.43, `k` 0.31, `o` 0.06 | not scored |
| ZL | `h` | 183 (A 79, B 104) | `e` -7.21, `ch` -8.76, `ckh` -9.04 | 1.00 | -4.37 | -2.91 | `k` 0.26, `cth` 0.14, `t` 0.13 | `y` 0.58, `e` 0.15, `o` 0.08 | not scored |
| IT | `g` | 70 (A 41, B 29) | `s` -5.53, `y` -5.64, `m` -5.83 | 0.48 | -4.50 | -2.86 | `e` 0.23, `^` 0.20, `l` 0.13 | `$` 0.91, `a` 0.03, `e` 0.01 | not scored |
| IT | `x` | 25 (A 0, B 25) | `s` -5.45, `f` -6.05, `d` -6.20 | 0.96 | -4.73 | -2.86 | `^` 0.24, `o` 0.20, `l` 0.12 | `o` 0.32, `a` 0.32, `$` 0.24 | not scored |
| IT | `c` | 115 (A 64, B 51) | `o` -6.46, `l` -7.58, `ch` -7.89 | 1.00 | -5.17 | -2.51 | `^` 0.54, `o` 0.17, `ch` 0.08 | `t` 0.32, `s` 0.28, `k` 0.21 | not scored |
| IT | `h` | 162 (A 50, B 112) | `e` -6.78, `ch` -8.37, `ckh` -8.94 | 1.00 | -4.42 | -2.98 | `k` 0.25, `ckh` 0.14, `t` 0.14 | `y` 0.67, `e` 0.14, `o` 0.05 | not scored |

Verdict: `g`: control-failed (ZL control-failed, IT2a control-failed); `x`: control-failed (ZL control-failed, IT2a control-failed); `b`: control-failed (ZL only); `j`: control-failed (ZL only); `c`: control-failed (ZL control-failed, IT2a control-failed); `h`: control-failed (ZL control-failed, IT2a control-failed).
