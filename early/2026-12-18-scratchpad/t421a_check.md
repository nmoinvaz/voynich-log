## T421a: is `g` a variant of the line-end `m`?

Line-final words only. Features: glyph before the closer, first glyph, length, line word count; naive Bayes per final glyph (candidates with >= 40 line-final tokens per layout). LL = mean log-likelihood of `g`'s line-final words under each candidate's model. Support = share of 1000 page bootstraps won. Controls: 200 draws at the cell's own `g` count.

### Controls

| Transcription | Cell | n | m plant: m wins | Fit bar (m plant LL 5th pct) | Other source: m wins (true source named) | Own sign (mix without m): m wins | Pass |
|---|---|---:|---:|---:|---:|---:|---|
| ZL | A+B | 86 | 0.99 | -6.15 | 0.01 (0.90) | 0.00 | pass |
| ZL | A | 50 | 0.92 | -6.54 | 0.15 (0.80) | 0.10 | FAIL |
| ZL | B | 36 | 1.00 | -5.90 | 0.00 (0.81) | 0.00 | pass |
| IT | A+B | 53 | 0.95 | -6.52 | 0.04 (0.90) | 0.12 | pass |
| IT | A | 31 | 0.62 | -7.17 | 0.14 (0.81) | 0.66 | FAIL |
| IT | B | 22 | 0.98 | -6.18 | 0.03 (0.85) | 0.01 | pass |

### Voynich

| Transcription | Cell | `g` line-final tokens | Best candidates (LL) | LL_m | Winner (support) | Winner per feature alone | Reading |
|---|---|---:|---|---:|---|---|---|
| ZL | A+B | 86 | `y` -9.22, `r` -9.58, `l` -10.08, `m` -10.19 | -10.19 | `y` (0.81) | pen `y`, first `r`, len `y`, crowd `m` | behaves like y |
| ZL | A | 50 | `y` -9.01, `r` -10.50, `m` -10.78, `l` -10.82 | -10.78 | `y` (1.00) | pen `y`, first `r`, len `y`, crowd `l` | not scored (control failed) |
| ZL | B | 36 | `r` -8.30, `l` -9.04, `m` -9.38, `y` -9.52 | -9.38 | `r` (0.99) | pen `r`, first `r`, len `r`, crowd `m` | behaves like r |
| IT | A+B | 53 | `s` -8.17, `y` -9.17, `m` -9.96, `r` -10.32 | -9.96 | `s` (0.98) | pen `s`, first `m`, len `s`, crowd `m` | behaves like s |
| IT | A | 31 | `s` -8.58, `y` -9.05, `m` -10.01, `r` -10.91 | -10.01 | `s` (0.72) | pen `s`, first `m`, len `s`, crowd `m` | not scored (control failed) |
| IT | B | 22 | `d` -7.55, `s` -7.58, `y` -9.34, `r` -9.49 | -9.89 | `d` (0.55) | pen `s`, first `d`, len `s`, crowd `m` | undecided |

### Descriptive: ZL's line-final `g` split by IT2a's reading at the same spot (ZL A+B models)

| Subset | Tokens | LL_m | Best candidates (LL) |
|---|---:|---:|---|
| IT2a ends in `g` | 26 | -10.38 | `y` -9.20, `r` -9.88, `m` -10.38 |
| IT2a ends in `m` | 24 | -8.15 | `r` -7.64, `l` -7.68, `m` -8.15 |
| IT2a not aligned | 32 | -11.62 | `y` -8.87, `r` -10.90, `m` -11.62 |
| IT2a other | 4 | -9.81 | `y` -8.13, `r` -8.69, `l` -8.86 |

### Descriptive: `g` and `m` by layout

| Transcription | Layout | `g` tokens | `g` line-final | `m` tokens | `m` line-final | line-final `g` / `m` |
|---|---|---:|---:|---:|---:|---:|
| ZL | A | 67 | 50 | 340 | 171 | 0.29 |
| ZL | B | 47 | 36 | 565 | 441 | 0.08 |
| IT | A | 41 | 31 | 371 | 189 | 0.16 |
| IT | B | 29 | 22 | 599 | 467 | 0.05 |

### Descriptive: glyph before the closer in line-final words (share of each final glyph's tokens; added after the first run)

| Transcription | Final | Tokens | Glyph before the closer (top 6) |
|---|---|---:|---|
| ZL | `g` | 86 | `e` 0.17, `l` 0.14, `a` 0.14, `o` 0.12, `d` 0.10, `#` 0.10 |
| ZL | `m` | 612 | `a` 0.78, `o` 0.15, `i` 0.05, `#` 0.01, `y` 0.00, `l` 0.00 |
| ZL | `r` | 348 | `a` 0.53, `o` 0.34, `i` 0.05, `#` 0.02, `l` 0.02, `y` 0.02 |
| ZL | `y` | 1581 | `d` 0.41, `e` 0.10, `l` 0.09, `r` 0.08, `k` 0.07, `t` 0.05 |
| ZL | `s` | 138 | `#` 0.26, `l` 0.25, `o` 0.17, `e` 0.07, `a` 0.06, `y` 0.06 |
| ZL | `l` | 441 | `a` 0.52, `o` 0.41, `d` 0.02, `ch` 0.01, `y` 0.01, `n` 0.00 |
| ZL | `d` | 103 | `o` 0.27, `l` 0.19, `y` 0.15, `#` 0.12, `e` 0.11, `ch` 0.06 |
| IT | `g` | 53 | `e` 0.26, `l` 0.15, `#` 0.15, `o` 0.11, `d` 0.09, `r` 0.06 |
| IT | `m` | 656 | `a` 0.73, `o` 0.16, `i` 0.06, `#` 0.01, `l` 0.01, `d` 0.01 |
| IT | `r` | 336 | `a` 0.54, `o` 0.33, `i` 0.04, `l` 0.03, `#` 0.02, `y` 0.01 |
| IT | `y` | 1575 | `d` 0.41, `e` 0.10, `l` 0.10, `r` 0.08, `k` 0.08, `t` 0.05 |
| IT | `s` | 145 | `#` 0.24, `l` 0.23, `o` 0.21, `e` 0.07, `a` 0.06, `y` 0.06 |
| IT | `l` | 441 | `a` 0.51, `o` 0.43, `d` 0.02, `y` 0.01, `ch` 0.01, `r` 0.01 |
| IT | `d` | 112 | `o` 0.28, `l` 0.18, `#` 0.13, `y` 0.12, `e` 0.12, `ch` 0.06 |

Verdict: A+B: undecided (ZL behaves like y, IT2a behaves like s); A: not scorable (ZL fail, IT2a fail); B: undecided (ZL behaves like r, IT2a undecided).
