## T209: scorecard check against earlier results

| Trait | Earlier A / B | Scorecard A / B | Within tolerance |
|---|---|---|---|
| Edge MI excess | +0.118 / +0.226 | +0.119 / +0.225 | yes |
| R (edge / within-word) | 0.08 / 0.14 | 0.08 / 0.14 | yes |
| Near-repeat excess | +25.0% / +30.0% | +25.1% / +29.6% | yes |
| Types with a one-edit neighbor | 99.9% / 99.7% | 99.9% / 99.7% | yes |
| Halves MI / entropy | +0.189 / +0.259 | +0.189 / +0.259 | yes |
| First-line word gain (glyphs) | +0.270 / +0.380 | +0.272 / +0.383 | yes |
| Line-final shortening | -3.1% / +6.9% | -3.1% / +6.9% | yes |
| Last-line fill | 0.66 / 0.63 | 0.66 / 0.63 | yes |

All checks pass: True

## T209: scorecard, A layout (✓ = within the band around Voynich A)

| Trait | Voynich A | Latin (11,194) | Italian (11,194) | Timm (10,777) | Naibbe (11,194) |
|---|---:|---:|---:|---:|---:|
| Edge MI excess | +0.119 | +0.050 ✗ | +0.089 ✓ | +0.018 ✗ | +0.005 ✗ |
| R (edge / within-word) | 0.08 | 0.07 ✓ | 0.10 ✓ | 0.01 ✗ | 0.00 ✗ |
| Line reset (across / within) | -0.00 | 1.15 ✗ | 0.93 ✗ | 2.71 ✗ | 2.48 ✗ |
| Word-pair MI excess | +0.060 | +0.192 ✗ | +0.457 ✗ | +0.052 ✓ | +0.026 ✗ |
| Near-repeat excess | +25.1% | -33.6% ✗ | -19.5% ✗ | +14.6% ✗ | -13.3% ✗ |
| Types with a one-edit neighbor | 99.9% | 58.6% ✗ | 57.7% ✗ | 97.3% ✓ | 99.2% ✓ |
| Halves MI / entropy | +0.189 | +0.290 ✗ | +0.349 ✗ | +0.281 ✗ | +0.245 ✗ |
| Vocabulary drift (rho, p) | +0.27, p 0.005 | +0.18, p 0.005 ✓ | +0.23, p 0.005 ✓ | +0.09, p 0.025 ✗ | +0.02, p 0.313 ✗ |
| Types per 10k tokens | 2,966 | 2,649 ✓ | 1,858 ✗ | 2,121 ✗ | 2,986 ✓ |
| Line-start same first glyph (ratio) (layout) | 0.39 | 0.98 ✗ | 1.13 ✗ | 1.06 ✗ | 0.96 ✗ |
| First-line word gain (glyphs) (layout) | +0.272 | +0.063 ✗ | +0.103 ✗ | +0.007 ✗ | -0.029 ✗ |
| Line-final shortening (layout) | -3.1% | -2.8% ✓ | +2.9% ✗ | -1.8% ✓ | +1.9% ✗ |
| Last-line fill (layout) | 0.66 | 0.64 ✓ | 0.67 ✓ | 0.64 ✓ | 0.65 ✓ |
| Core traits missed | - | 6 | 6 | 7 | 7 |

## T209: scorecard, B layout (✓ = within the band around Voynich B)

| Trait | Voynich B | Latin (22,996) | Italian (22,996) | Timm (10,495) | Naibbe (22,996) |
|---|---:|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.034 ✗ | +0.094 ✗ | +0.018 ✗ | +0.004 ✗ |
| R (edge / within-word) | 0.14 | 0.05 ✗ | 0.12 ✓ | 0.01 ✗ | 0.00 ✗ |
| Line reset (across / within) | 0.01 | 1.29 ✗ | 1.11 ✗ | 1.94 ✗ | -0.98 ✗ |
| Word-pair MI excess | +0.081 | +0.176 ✗ | +0.407 ✗ | +0.058 ✗ | +0.029 ✗ |
| Near-repeat excess | +29.6% | -40.9% ✗ | -20.4% ✗ | +21.6% ✗ | -10.5% ✗ |
| Types with a one-edit neighbor | 99.7% | 58.2% ✗ | 58.9% ✗ | 97.3% ✓ | 99.2% ✓ |
| Halves MI / entropy | +0.259 | +0.323 ✓ | +0.389 ✗ | +0.281 ✓ | +0.267 ✓ |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.15, p 0.005 ✓ | +0.32, p 0.005 ✓ | +0.17, p 0.005 ✓ | -0.01, p 0.667 ✗ |
| Types per 10k tokens | 2,307 | 3,068 ✗ | 1,838 ✓ | 2,121 ✓ | 2,986 ✗ |
| Line-start same first glyph (ratio) (layout) | 0.58 | 1.06 ✗ | 0.96 ✗ | 1.06 ✗ | 1.02 ✗ |
| First-line word gain (glyphs) (layout) | +0.383 | +0.026 ✗ | +0.031 ✗ | +0.023 ✗ | +0.012 ✗ |
| Line-final shortening (layout) | +6.9% | +0.8% ✗ | +6.0% ✓ | -0.0% ✗ | -0.9% ✗ |
| Last-line fill (layout) | 0.63 | 0.56 ✓ | 0.57 ✓ | 0.61 ✓ | 0.59 ✓ |
| Core traits missed | - | 7 | 6 | 5 | 7 |

## T183 recheck with equal page sizes

| Herbal A pages | As run in T183 | Each page cut to 80 words |
|---:|---|---|
| 51 | +0.20, p 0.005 | +0.21, p 0.005 |

