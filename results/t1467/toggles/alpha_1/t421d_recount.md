## T421d: are the rare glyphs slips of a common glyph, judged by their neighbors?

Features: unit before, unit after, word's place in the line; naive Bayes per common unit (20 commonest with >= 200 tokens). LL = mean log-likelihood of the glyph's tokens; 200 draws per control at the glyph's own count; support from 1000 page bootstraps.

### Controls

| Transcription | Glyph | n | Slip source named | Slip LL mean (5th pct) | Letter best-other LL mean (95th pct) | Pass |
|---|---|---:|---:|---:|---:|---|
| ZL | `g` | 114 | 0.99 | -3.39 (-4.71) | -4.96 (-2.87) | FAIL |
| ZL | `x` | 19 | 0.94 | -3.19 (-4.72) | -4.80 (-2.84) | FAIL |
| ZL | `b` | 15 | 0.95 | -3.24 (-4.98) | -4.80 (-2.60) | FAIL |
| ZL | `j` | 10 | 0.91 | -3.54 (-4.98) | -4.79 (-2.42) | FAIL |
| ZL | `c` | 94 | 0.99 | -3.31 (-4.49) | -4.73 (-2.58) | FAIL |
| ZL | `h` | 183 | 0.98 | -3.20 (-4.33) | -4.93 (-2.92) | FAIL |
| IT | `g` | 70 | 0.99 | -3.30 (-4.75) | -4.87 (-2.86) | FAIL |
| IT | `x` | 25 | 0.98 | -3.44 (-4.83) | -4.95 (-2.86) | FAIL |
| IT | `c` | 115 | 0.99 | -3.36 (-4.42) | -4.81 (-2.52) | FAIL |
| IT | `h` | 162 | 0.98 | -3.31 (-4.40) | -4.88 (-2.99) | FAIL |

### Voynich

| Transcription | Glyph | Tokens | Best units (LL) | Support | Slip-of-c* bar (5th pct) | Letter 95th pct | Before (top 3) | After (top 3) | Reading |
|---|---|---|---|---:|---:|---:|---|---|---|
| ZL | `g` | 114 (A 67, B 47) | `m` -5.23, `s` -5.67, `y` -6.32 | 0.95 | -1.92 | -2.87 | `e` 0.17, `a` 0.16, `o` 0.14 | `$` 0.95, `o` 0.03, `a` 0.02 | not scored |
| ZL | `x` | 19 (A 0, B 19) | `s` -5.23, `f` -5.91, `d` -6.24 | 0.99 | -4.67 | -2.84 | `^` 0.32, `l` 0.16, `r` 0.16 | `o` 0.37, `$` 0.26, `a` 0.26 | not scored |
| ZL | `b` | 15 (A 13, B 2) | `y` -2.48, `s` -3.52, `d` -4.80 | 1.00 | -4.35 | -2.60 | `e` 1.00 | `$` 1.00 | not scored |
| ZL | `j` | 10 (A 6, B 4) | `r` -4.41, `l` -4.90, `s` -5.66 | 0.93 | -3.94 | -2.42 | `a` 0.40, `o` 0.40, `^` 0.10 | `y` 0.40, `$` 0.30, `a` 0.30 | not scored |
| ZL | `c` | 94 (A 68, B 26) | `o` -6.05, `l` -7.65, `y` -8.06 | 1.00 | -5.20 | -2.58 | `^` 0.46, `o` 0.18, `ch` 0.10 | `t` 0.43, `k` 0.31, `o` 0.06 | not scored |
| ZL | `h` | 183 (A 79, B 104) | `e` -7.14, `ckh` -8.44, `ch` -8.55 | 1.00 | -4.37 | -2.92 | `k` 0.26, `cth` 0.14, `t` 0.13 | `y` 0.58, `e` 0.15, `o` 0.08 | not scored |
| IT | `g` | 70 (A 41, B 29) | `s` -5.50, `y` -5.63, `m` -5.70 | 0.45 | -4.52 | -2.86 | `e` 0.23, `^` 0.20, `l` 0.13 | `$` 0.91, `a` 0.03, `e` 0.01 | not scored |
| IT | `x` | 25 (A 0, B 25) | `s` -5.44, `f` -6.01, `d` -6.20 | 0.96 | -4.76 | -2.86 | `^` 0.24, `o` 0.20, `l` 0.12 | `o` 0.32, `a` 0.32, `$` 0.24 | not scored |
| IT | `c` | 115 (A 64, B 51) | `o` -6.46, `l` -7.54, `ch` -7.87 | 1.00 | -5.17 | -2.52 | `^` 0.54, `o` 0.17, `ch` 0.08 | `t` 0.32, `s` 0.28, `k` 0.21 | not scored |
| IT | `h` | 162 (A 50, B 112) | `e` -6.76, `ch` -8.26, `ckh` -8.33 | 1.00 | -4.42 | -2.99 | `k` 0.25, `ckh` 0.14, `t` 0.14 | `y` 0.67, `e` 0.14, `o` 0.05 | not scored |

Verdict: `g`: control-failed (ZL control-failed, IT2a control-failed); `x`: control-failed (ZL control-failed, IT2a control-failed); `b`: control-failed (ZL only); `j`: control-failed (ZL only); `c`: control-failed (ZL control-failed, IT2a control-failed); `h`: control-failed (ZL control-failed, IT2a control-failed).
