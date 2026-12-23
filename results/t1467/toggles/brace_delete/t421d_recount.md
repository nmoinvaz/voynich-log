## T421d: are the rare glyphs slips of a common glyph, judged by their neighbors?

Features: unit before, unit after, word's place in the line; naive Bayes per common unit (20 commonest with >= 200 tokens). LL = mean log-likelihood of the glyph's tokens; 200 draws per control at the glyph's own count; support from 1000 page bootstraps.

### Controls

| Transcription | Glyph | n | Slip source named | Slip LL mean (5th pct) | Letter best-other LL mean (95th pct) | Pass |
|---|---|---:|---:|---:|---:|---|
| ZL | `g` | 114 | 1.00 | -3.26 (-4.84) | -4.67 (-2.59) | FAIL |
| ZL | `x` | 21 | 0.94 | -3.21 (-4.63) | -4.70 (-2.67) | FAIL |
| ZL | `b` | 15 | 0.95 | -3.02 (-4.43) | -4.79 (-2.52) | FAIL |
| ZL | `j` | 10 | 0.96 | -3.43 (-4.82) | -4.67 (-2.61) | FAIL |
| IT | `g` | 70 | 0.99 | -3.24 (-4.55) | -4.93 (-2.96) | FAIL |
| IT | `x` | 25 | 0.98 | -3.39 (-4.60) | -4.74 (-3.00) | FAIL |
| IT | `c` | 115 | 0.99 | -3.39 (-4.52) | -4.68 (-2.47) | FAIL |
| IT | `h` | 162 | 1.00 | -3.27 (-4.74) | -4.71 (-2.47) | FAIL |

### Voynich

| Transcription | Glyph | Tokens | Best units (LL) | Support | Slip-of-c* bar (5th pct) | Letter 95th pct | Before (top 3) | After (top 3) | Reading |
|---|---|---|---|---:|---:|---:|---|---|---|
| ZL | `g` | 114 (A 67, B 47) | `m` -5.35, `s` -5.71, `y` -6.08 | 0.90 | -1.95 | -2.59 | `e` 0.17, `a` 0.16, `o` 0.14 | `$` 0.95, `o` 0.03, `a` 0.02 | not scored |
| ZL | `x` | 21 (A 0, B 21) | `s` -5.11, `f` -6.18, `d` -6.33 | 1.00 | -4.60 | -2.67 | `^` 0.29, `l` 0.14, `r` 0.14 | `$` 0.33, `o` 0.33, `a` 0.24 | not scored |
| ZL | `b` | 15 (A 13, B 2) | `y` -2.47, `s` -3.50, `d` -4.79 | 1.00 | -4.16 | -2.52 | `e` 1.00 | `$` 1.00 | not scored |
| ZL | `j` | 10 (A 6, B 4) | `r` -4.40, `l` -4.90, `s` -5.65 | 0.92 | -3.95 | -2.61 | `a` 0.40, `o` 0.40, `^` 0.10 | `y` 0.40, `$` 0.30, `a` 0.30 | not scored |
| IT | `g` | 70 (A 41, B 29) | `s` -5.53, `y` -5.64, `m` -5.83 | 0.50 | -4.58 | -2.96 | `e` 0.23, `^` 0.20, `l` 0.13 | `$` 0.91, `a` 0.03, `e` 0.01 | not scored |
| IT | `x` | 25 (A 0, B 25) | `s` -5.45, `f` -6.05, `d` -6.20 | 0.96 | -4.84 | -3.00 | `^` 0.24, `o` 0.20, `l` 0.12 | `o` 0.32, `a` 0.32, `$` 0.24 | not scored |
| IT | `c` | 115 (A 64, B 51) | `o` -6.46, `l` -7.58, `ch` -7.89 | 1.00 | -5.23 | -2.47 | `^` 0.54, `o` 0.17, `ch` 0.08 | `t` 0.32, `s` 0.28, `k` 0.21 | not scored |
| IT | `h` | 162 (A 50, B 112) | `e` -6.78, `ch` -8.37, `ckh` -8.94 | 1.00 | -4.43 | -2.47 | `k` 0.25, `ckh` 0.14, `t` 0.14 | `y` 0.67, `e` 0.14, `o` 0.05 | not scored |

Verdict: `g`: control-failed (ZL control-failed, IT2a control-failed); `x`: control-failed (ZL control-failed, IT2a control-failed); `b`: control-failed (ZL only); `j`: control-failed (ZL only); `c`: control-failed (IT2a only); `h`: control-failed (IT2a only).
